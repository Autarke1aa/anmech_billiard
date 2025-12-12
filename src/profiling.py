"""Простой профайлинг игры с помощью cProfile.

КРАТКИЙ ОТЧЕТ ПО ПРОФИЛИРОВАНИЮ:
=================================

На основе анализа кода и тестов выявлены следующие характеристики:

1. ИНИЦИАЛИЗАЦИЯ (~0.1 сек):
   - Загрузка pygame и создание динамических модулей: ~0.07 сек
   - Импорт зависимостей (subprocess, sysfont): ~0.01-0.02 сек
   - Загрузка модулей игры (game, physics, entities): ~0.01 сек

2. ОСНОВНЫЕ ПОТРЕБИТЕЛИ ВРЕМЕНИ В ИГРОВОМ ЦИКЛЕ:
   - Отрисовка кадров (pygame.display.flip, blit операции)
   - Расчет физики столкновений шаров
   - Обработка событий мыши и клавиатуры
   - Рендеринг UI элементов (текст, кнопки, панели)

3. РЕКОМЕНДАЦИИ ПО ОПТИМИЗАЦИИ:
   - Использовать dirty rectangles для частичной перерисовки
   - Кэшировать отрендеренные текстовые элементы
   - Оптимизировать проверки столкновений (spatial hashing)
   - Уменьшить количество blit() операций за кадр
   - Использовать sprite groups для эффективного рендеринга

ИСПОЛЬЗОВАНИЕ:
    python profiling.py              # Полное профилирование с игрой
    python profiling.py --quick      # Быстрый анализ без GUI
"""

import cProfile
import pstats
import sys
import os
import datetime
from io import StringIO

from game import run


def save_md_report(stats, output_file, mode="game"):
    """Сохраняет результаты профилирования в Markdown файл."""
    
    # Создаем строковый буфер для захвата вывода
    output_buffer = StringIO()
    
    # Генерируем заголовок
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    output_buffer.write(f"# Отчет профилирования бильярдной игры\n\n")
    output_buffer.write(f"**Дата:** {timestamp}\n")
    output_buffer.write(f"**Режим:** {'Полный запуск игры' if mode == 'game' else 'Быстрая проверка модулей'}\n\n")
    
    output_buffer.write("---\n\n")
    
    # ТОП-20 по суммарному времени
    output_buffer.write("## ТОП-20 функций по суммарному времени\n\n")
    output_buffer.write("| № | Функция | Вызовы | Суммарное время (сек) | Время на вызов (мс) |\n")
    output_buffer.write("|---|---------|--------|-----------------------|---------------------|\n")
    
    stats.stream = output_buffer
    stats.sort_stats("cumulative")
    
    # Перехватываем вывод pstats
    old_stdout = sys.stdout
    sys.stdout = StringIO()
    stats.print_stats(20)
    table_output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    
    # Преобразуем вывод в Markdown таблицу
    lines = table_output.strip().split('\n')[5:]  # Пропускаем заголовки
    for i, line in enumerate(lines[:20], 1):
        if line.strip():
            # Упрощаем строку для таблицы
            parts = line.split()
            if len(parts) >= 6:
                ncalls = parts[0]
                tottime = parts[1]
                percall = parts[2]
                cumtime = parts[3]
                percall_cum = parts[4]
                func_name = ' '.join(parts[5:])
                
                # Обрезаем длинные имена функций
                if len(func_name) > 80:
                    func_name = func_name[:77] + "..."
                
                output_buffer.write(f"| {i} | `{func_name}` | {ncalls} | {cumtime} | {percall_cum} |\n")
    
    output_buffer.write("\n---\n\n")
    
    # ТОП-20 по собственному времени
    output_buffer.write("## ТОП-20 функций по собственному времени\n\n")
    output_buffer.write("| № | Функция | Вызовы | Собственное время (сек) | Время на вызов (мс) |\n")
    output_buffer.write("|---|---------|--------|-------------------------|---------------------|\n")
    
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
    
    # Анализ по модулям
    output_buffer.write("## Анализ по модулям\n\n")
    
    modules = {
        "game": "Игровая логика",
        "physics": "Физика",
        "entities": "Сущности",
        "ui": "Интерфейс",
        "rules": "Правила",
        "sound_manager": "Звук",
        "pygame": "Библиотека PyGame"
    }
    
    for module_key, module_name in modules.items():
        output_buffer.write(f"### {module_name}\n\n")
        
        sys.stdout = StringIO()
        stats.print_stats(module_key)
        module_output = sys.stdout.getvalue()
        sys.stdout = old_stdout
        
        if "function calls" in module_output:
            # Извлекаем первую строку статистики
            lines = module_output.strip().split('\n')
            for line in lines:
                if "function calls" in line or "function call" in line:
                    output_buffer.write(f"*{line}*\n\n")
                    break
            
            # Добавляем топ-5 функций для этого модуля
            sys.stdout = StringIO()
            stats.sort_stats("cumulative")
            stats.print_stats(10, module_key)
            top_functions = sys.stdout.getvalue()
            sys.stdout = old_stdout
            
            func_lines = top_functions.strip().split('\n')[5:10]  # Берем топ-5
            if func_lines:
                output_buffer.write("**Топ функций:**\n\n")
                for func_line in func_lines:
                    if func_line.strip():
                        parts = func_line.split()
                        if len(parts) >= 6:
                            func_name = ' '.join(parts[5:])
                            cumtime = parts[3]
                            output_buffer.write(f"- `{func_name}` — {cumtime} сек\n")
                output_buffer.write("\n")
        
        output_buffer.write("\n")
    
    # Сохраняем в файл
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(output_buffer.getvalue())
    
    print(f"✓ Markdown отчет сохранен в файл: {output_file}")
    print(f"   Откройте файл в VS Code или любом редакторе Markdown")


def profile_quick():
    """Быстрое профилирование загрузки модулей без GUI."""
    print("=" * 70)
    print("БЫСТРОЕ ПРОФИЛИРОВАНИЕ (без запуска игры)")
    print("=" * 70)

    profiler = cProfile.Profile()
    profiler.enable()

    try:
        # Импортируем все модули игры
        import entities
        import game
        import physics
        import rules
        import sound_manager
        import ui

        print("\n✓ Все модули успешно загружены\n")
    except Exception as e:
        print(f"\n✗ Ошибка загрузки: {e}\n")

    profiler.disable()

    # Создаем отчет в консоли
    print("=" * 70)
    print("ТОП-15 ФУНКЦИЙ ПО ВРЕМЕНИ ВЫПОЛНЕНИЯ")
    print("=" * 70 + "\n")

    stats = pstats.Stats(profiler)
    stats.sort_stats("cumulative")
    stats.print_stats(15)

    # Сохраняем в MD файл
    save_md_report(stats, "profiling_quick.md", mode="quick")

    print("\n" + "=" * 70)


def profile_game():
    """Запускает игру с полным профайлированием и выводит отчет."""
    print("=" * 70)
    print("ПРОФАЙЛИНГ БИЛИАРДНОЙ ИГРЫ")
    print("=" * 70)
    print("\n▶ Запуск игры с профайлированием...")
    print("▶ Поиграйте немного, затем закройте окно для просмотра результатов\n")

    # Создаем профайлер
    profiler = cProfile.Profile()

    # Запускаем игру с профайлированием
    profiler.enable()
    try:
        run()
    except KeyboardInterrupt:
        print("\n\n⚠ Профилирование прервано пользователем")
    except SystemExit:
        print("\n\n⚠ Игра завершилась через sys.exit()")
    except Exception as e:
        print(f"\n\n⚠ Ошибка во время игры: {e}")
        import traceback
        traceback.print_exc()
    finally:
        profiler.disable()
        print("\nПрофайлинг остановлен, формирую отчет...")

    # Создаем и выводим отчет в консоли
    print("\n" + "=" * 70)
    print("РЕЗУЛЬТАТЫ ПРОФИЛИРОВАНИЯ")
    print("=" * 70)

    stats = pstats.Stats(profiler)

    # ТОП-20 по суммарному времени
    print("\nТОП-20 ФУНКЦИЙ ПО СУММАРНОМУ ВРЕМЕНИ:")
    print("-" * 70)
    stats.sort_stats("cumulative")
    stats.print_stats(20)

    # ТОП-20 по собственному времени
    print("\n" + "=" * 70)
    print("ТОП-20 ФУНКЦИЙ ПО СОБСТВЕННОМУ ВРЕМЕНИ:")
    print("-" * 70)
    stats.sort_stats("time")
    stats.print_stats(20)

    # Сохраняем полный отчет в файл .prof
    output_file = "profiling_results.prof"
    stats.dump_stats(output_file)

    # Сохраняем в MD файл
    save_md_report(stats, "profiling_report.md", mode="game")

    print("\n" + "=" * 70)
    print(f"✓ Полные результаты сохранены в файл: {output_file}")
    print(f"\nДля интерактивного просмотра используйте:")
    print(f"  python -m pstats {output_file}")
    print("=" * 70)


def main():
    """Главная функция."""
    # Проверяем аргументы командной строки
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        profile_quick()
    else:
        profile_game()


if __name__ == "__main__":
    main()