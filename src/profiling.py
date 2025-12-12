"""Simple game profiling with cProfile.

BRIEF PROFILING REPORT:
=================================

Based on code analysis and tests, the following characteristics were identified:

1. INITIALIZATION (~0.1 sec):
   - Loading pygame and creating dynamic modules: ~0.07 sec
   - Importing dependencies (subprocess, sysfont): ~0.01-0.02 sec
   - Loading game modules (game, physics, entities): ~0.01 sec

2. MAIN TIME CONSUMERS IN THE GAME LOOP:
   - Frame rendering (pygame.display.flip, blit operations)
   - Ball collision physics calculation
   - Mouse and keyboard event handling
   - UI elements rendering (text, buttons, panels)

3. OPTIMIZATION RECOMMENDATIONS:
   - Use dirty rectangles for partial redraws
   - Cache rendered text elements
   - Optimize collision checks (spatial hashing)
   - Reduce the number of blit() operations per frame
   - Use sprite groups for efficient rendering

USAGE:
    python profiling.py              # Full profiling with the game
    python profiling.py --quick      # Quick analysis without GUI
"""

import cProfile
import pstats
import sys
import os
import datetime
from io import StringIO

from game import run


def save_md_report(stats, output_file, mode="game"):
    """Saves profiling results to a Markdown file."""
    
    # Create a string buffer to capture output
    output_buffer = StringIO()
    
    # Generate header
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    output_buffer.write(f"# Billiard Game Profiling Report\n\n")
    output_buffer.write(f"**Date:** {timestamp}\n")
    output_buffer.write(f"**Mode:** {'Full game run' if mode == 'game' else 'Quick module check'}\n\n")
    
    output_buffer.write("---\n\n")
    
    # TOP-20 by cumulative time
    output_buffer.write("## TOP-20 Functions by Cumulative Time\n\n")
    output_buffer.write("| # | Function | Calls | Cumulative Time (sec) | Time per Call (ms) |\n")
    output_buffer.write("|---|----------|-------|-----------------------|-------------------|\n")
    
    stats.stream = output_buffer
    stats.sort_stats("cumulative")
    
    # Capture pstats output
    old_stdout = sys.stdout
    sys.stdout = StringIO()
    stats.print_stats(20)
    table_output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    
    # Convert output to Markdown table
    lines = table_output.strip().split('\n')[5:]  # Skip headers
    for i, line in enumerate(lines[:20], 1):
        if line.strip():
            # Simplify the line for the table
            parts = line.split()
            if len(parts) >= 6:
                ncalls = parts[0]
                tottime = parts[1]
                percall = parts[2]
                cumtime = parts[3]
                percall_cum = parts[4]
                func_name = ' '.join(parts[5:])
                
                # Truncate long function names
                if len(func_name) > 80:
                    func_name = func_name[:77] + "..."
                
                output_buffer.write(f"| {i} | `{func_name}` | {ncalls} | {cumtime} | {percall_cum} |\n")
    
    output_buffer.write("\n---\n\n")
    
    # TOP-20 by own time
    output_buffer.write("## TOP-20 Functions by Own Time\n\n")
    output_buffer.write("| # | Function | Calls | Own Time (sec) | Time per Call (ms) |\n")
    output_buffer.write("|---|----------|-------|---------------|-------------------|\n")
    
    sys.stdout = StringIO()
    stats.sort_stats("time")
    stats.print_stats(20)
    table_output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    
    lines = table_output.strip().split('\n')[5:]
    for i, line in enumerate(lines[:20], 1):
        if line.strip():
            parts = line.split()
            if len(parts) >= 6:
                ncalls = parts[0]
                tottime = parts[1]
                percall = parts[2]
                cumtime = parts[3]
                percall_cum = parts[4]
                func_name = ' '.join(parts[5:])
                
                if len(func_name) > 80:
                    func_name = func_name[:77] + "..."
                
                output_buffer.write(f"| {i} | `{func_name}` | {ncalls} | {tottime} | {percall} |\n")
    
    output_buffer.write("\n---\n\n")
    
    # Module analysis
    output_buffer.write("## Module Analysis\n\n")
    
    modules = {
        "game": "Game Logic",
        "physics": "Physics",
        "entities": "Entities",
        "ui": "Interface",
        "rules": "Rules",
        "sound_manager": "Sound",
        "pygame": "PyGame Library"
    }
    
    for module_key, module_name in modules.items():
        output_buffer.write(f"### {module_name}\n\n")
        
        sys.stdout = StringIO()
        stats.print_stats(module_key)
        module_output = sys.stdout.getvalue()
        sys.stdout = old_stdout
        
        if "function calls" in module_output:
            # Extract the first line of statistics
            lines = module_output.strip().split('\n')
            for line in lines:
                if "function calls" in line or "function call" in line:
                    output_buffer.write(f"*{line}*\n\n")
                    break
            
            # Add top-5 functions for this module
            sys.stdout = StringIO()
            stats.sort_stats("cumulative")
            stats.print_stats(10, module_key)
            top_functions = sys.stdout.getvalue()
            sys.stdout = old_stdout
            
            func_lines = top_functions.strip().split('\n')[5:10]  # Take top-5
            if func_lines:
                output_buffer.write("**Top functions:**\n\n")
                for func_line in func_lines:
                    if func_line.strip():
                        parts = func_line.split()
                        if len(parts) >= 6:
                            func_name = ' '.join(parts[5:])
                            cumtime = parts[3]
                            output_buffer.write(f"- `{func_name}` — {cumtime} sec\n")
                output_buffer.write("\n")
        
        output_buffer.write("\n")
    
    # Save to file
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(output_buffer.getvalue())
    
    print(f"✓ Markdown report saved to file: {output_file}")
    print(f"   Open the file in VS Code or any Markdown editor")


def profile_quick():
    """Quick profiling of module loading without GUI."""
    print("=" * 70)
    print("QUICK PROFILING (without running the game)")
    print("=" * 70)

    profiler = cProfile.Profile()
    profiler.enable()

    try:
        # Import all game modules
        import entities
        import game
        import physics
        import rules
        import sound_manager
        import ui

        print("\n✓ All modules loaded successfully\n")
    except Exception as e:
        print(f"\n✗ Loading error: {e}\n")

    profiler.disable()

    # Create console report
    print("=" * 70)
    print("TOP-15 FUNCTIONS BY EXECUTION TIME")
    print("=" * 70 + "\n")

    stats = pstats.Stats(profiler)
    stats.sort_stats("cumulative")
    stats.print_stats(15)

    # Save to MD file
    save_md_report(stats, "profiling_quick.md", mode="quick")

    print("\n" + "=" * 70)


def profile_game():
    """Runs the game with full profiling and outputs a report."""
    print("=" * 70)
    print("BILLIARD GAME PROFILING")
    print("=" * 70)
    print("\n▶ Starting game with profiling...")
    print("▶ Play for a while, then close the window to view results\n")

    # Create profiler
    profiler = cProfile.Profile()

    # Run game with profiling
    profiler.enable()
    try:
        run()
    except KeyboardInterrupt:
        print("\n\n⚠ Profiling interrupted by user")
    except SystemExit:
        print("\n\n⚠ Game ended via sys.exit()")
    except Exception as e:
        print(f"\n\n⚠ Error during the game: {e}")
        import traceback
        traceback.print_exc()
    finally:
        profiler.disable()
        print("\nProfiling stopped, generating report...")

    # Create and output console report
    print("\n" + "=" * 70)
    print("PROFILING RESULTS")
    print("=" * 70)

    stats = pstats.Stats(profiler)

    # TOP-20 by cumulative time
    print("\nTOP-20 FUNCTIONS BY CUMULATIVE TIME:")
    print("-" * 70)
    stats.sort_stats("cumulative")
    stats.print_stats(20)

    # TOP-20 by own time
    print("\n" + "=" * 70)
    print("TOP-20 FUNCTIONS BY OWN TIME:")
    print("-" * 70)
    stats.sort_stats("time")
    stats.print_stats(20)

    # Save full report to .prof file
    output_file = "profiling_results.prof"
    stats.dump_stats(output_file)

    # Save to MD file
    save_md_report(stats, "profiling_report.md", mode="game")

    print("\n" + "=" * 70)
    print(f"✓ Full results saved to file: {output_file}")
    print(f"\nFor interactive viewing use:")
    print(f"  python -m pstats {output_file}")
    print("=" * 70)


def main():
    """Main function."""
    # Check command line arguments
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        profile_quick()
    else:
        profile_game()


if __name__ == "__main__":
    main()