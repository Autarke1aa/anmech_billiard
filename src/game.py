import sys
import math
from typing import Optional, Tuple, List

import pygame

from entities import Ball, RailSegment, Table
from physics import (
    apply_friction,
    create_standard_pockets,
    handle_segment_collisions,
    handle_wall_collision,
    is_ball_potted,
    reset_cue_ball,
    update_position,
)
from constants import (
    BALL_RADIUS,
    CUEBALL_IMAGE_PATH,
    DEBUG_OVERLAYS,
    FPS,
    MAX_DRAG_DIST,
    MIN_SPEED,
    POCKET_RADIUS,
    POWER_SCALE,
    TABLE_BOTTOM,
    TABLE_IMAGE_PATH,
    TABLE_LEFT,
    TABLE_RIGHT,
    TABLE_TOP,
    WINDOW_SIZE,
    POT_MESSAGE_DURATION,
)
from ui import (
    draw_aim_line,
    draw_ball,
    draw_calibration_points,
    draw_mouse_coords,
    draw_playfield_debug,
    draw_pockets_debug,
    draw_potted_message,
    draw_rail_segments_debug,
    draw_table,
    draw_cue_stick,
    draw_power_bar,
    draw_spin_widget,
    spin_offset_from_mouse,
    spin_widget_hit_test,
)

def _load_and_scale(path: str, size: Tuple[int, int], alpha: bool) -> pygame.Surface:
    try:
        surf = pygame.image.load(path)
        surf = surf.convert_alpha() if alpha else surf.convert()
    except pygame.error as exc:
        print(f"Could not load image '{path}': {exc}")
        pygame.quit()
        sys.exit(1)
    return pygame.transform.smoothscale(surf, size)


def _apply_shot_spin(cue_ball: Ball, spin_offset: Tuple[float, float]) -> None:
    """Convert spin widget offsets to initial angular velocity."""
    from constants import TOP_BACK_GAIN, SIDE_SPIN_GAIN  # avoid circular imports

    vx, vy = cue_ball.vx, cue_ball.vy
    v = math.hypot(vx, vy)
    if v <= 1e-6:
        cue_ball.wx = cue_ball.wy = cue_ball.wz = 0.0
        return

    R = float(cue_ball.radius)
    # Rolling angular velocity for the current v (pure rolling)
    wx_roll = -vy / R
    wy_roll = vx / R

    sx, sy = spin_offset  # [-1,1]
    # sy: topspin/backspin multiplier around the rolling axis
    mult = 1.0 + TOP_BACK_GAIN * sy
    cue_ball.wx = wx_roll * mult
    cue_ball.wy = wy_roll * mult

    # sx: side spin about z
    cue_ball.wz = SIDE_SPIN_GAIN * sx * (v / R)


def run() -> None:
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Billiard – one-ball practice (spin + rails)")
    clock = pygame.time.Clock()

    # images
    table_image = _load_and_scale(TABLE_IMAGE_PATH, WINDOW_SIZE, alpha=False)
    cueball_image = _load_and_scale(CUEBALL_IMAGE_PATH, (BALL_RADIUS * 2, BALL_RADIUS * 2), alpha=True)

    font = pygame.font.SysFont(None, 28)
    coord_font = pygame.font.SysFont(None, 22)

    # Table and objects
    table = Table(TABLE_LEFT, TABLE_RIGHT, TABLE_TOP, TABLE_BOTTOM)
    cue_ball = Ball(x=table.center_x, y=table.center_y, radius=BALL_RADIUS)
    pockets = create_standard_pockets(table, POCKET_RADIUS)

    rail_segments: List[RailSegment] = [
        # MIDDLE POCKETS
        RailSegment(736, 157, 750, 146),
        RailSegment(864, 157, 850, 146),
        RailSegment(736, 838, 750, 849),
        RailSegment(864, 838, 850, 849),

        # CORNERS
        RailSegment(170, 216, 141, 194),
        RailSegment(238, 155, 218, 126),
        RailSegment(1363, 155, 1382, 128),
        RailSegment(1427, 220, 1457, 192),
        RailSegment(170, 780, 140, 805),
        RailSegment(242, 841, 218, 874),
        RailSegment(1360, 840, 1380, 870),
        RailSegment(1427, 780, 1460, 807),
    ]

    # Aiming state (click-drag)
    aiming = False
    aim_start: Optional[Tuple[int, int]] = None
    aim_current: Optional[Tuple[int, int]] = None

    # Spin selector state
    spin_offset = (0.0, 0.0)
    dragging_spin = False

    # Debug / calibration clicks
    calibration_points: List[Tuple[int, int]] = []

    # Pot message
    last_potted_time: Optional[float] = None
    last_potted_text: Optional[str] = None

    total_time = 0.0
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        total_time += dt

        # ---------------- Events ----------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Right-click calibration
                if event.button == 3:
                    x, y = event.pos
                    calibration_points.append((x, y))
                    print(f"CALIBRATION CLICK at (x={x}, y={y})")
                    continue

                if event.button == 1:
                    # Spin widget grab has priority
                    if spin_widget_hit_test(event.pos):
                        dragging_spin = True
                        spin_offset = spin_offset_from_mouse(event.pos)
                        continue

                    # Aiming starts only when the ball is at rest
                    if (cue_ball.vx, cue_ball.vy) == (0.0, 0.0):
                        aiming = True
                        aim_start = (int(cue_ball.x), int(cue_ball.y))
                        aim_current = event.pos

            elif event.type == pygame.MOUSEMOTION:
                if dragging_spin:
                    spin_offset = spin_offset_from_mouse(event.pos)
                elif aiming:
                    aim_current = event.pos

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    if dragging_spin:
                        dragging_spin = False
                        continue

                    if aiming and aim_start is not None and aim_current is not None:
                        # Shot direction + strength from drag vector (existing behavior)
                        vx, vy = (0.0, 0.0)
                        # Keep the old scaling rule: v = drag_vector * POWER_SCALE
                        cx, cy = cue_ball.x, cue_ball.y
                        ax, ay = aim_current
                        dx = ax - cx
                        dy = ay - cy
                        dist = math.hypot(dx, dy)
                        if dist > MAX_DRAG_DIST:
                            dx *= MAX_DRAG_DIST / dist
                            dy *= MAX_DRAG_DIST / dist

                        vx = dx * POWER_SCALE
                        vy = dy * POWER_SCALE

                        cue_ball.set_velocity(vx, vy)
                        _apply_shot_spin(cue_ball, spin_offset)

                        # Reset spin to center after shot (common pool-game behavior)
                        spin_offset = (0.0, 0.0)

                    aiming = False
                    aim_start = None
                    aim_current = None

        # ---------------- Physics ----------------
        if (cue_ball.vx, cue_ball.vy) != (0.0, 0.0) or abs(getattr(cue_ball, 'wz', 0.0)) > 0.0:
            update_position(cue_ball, dt)

            if is_ball_potted(cue_ball, pockets):
                reset_cue_ball(cue_ball, table)
                last_potted_time = total_time
                last_potted_text = "Cue ball potted — respotted"
            else:
                handle_wall_collision(cue_ball, table)
                handle_segment_collisions(cue_ball, rail_segments)
                apply_friction(cue_ball, 0.0, dt, MIN_SPEED)

        # ---------------- Draw ----------------
        draw_table(screen, table_image)

        if DEBUG_OVERLAYS:
            draw_playfield_debug(screen, table)
            draw_pockets_debug(screen, pockets)
            draw_rail_segments_debug(screen, rail_segments)
            draw_calibration_points(screen, calibration_points)

        draw_ball(screen, cue_ball, cueball_image)

        if aiming and aim_start is not None and aim_current is not None:
            draw_cue_stick(screen, cue_ball, aim_current)
            draw_aim_line(screen, aim_start, aim_current)

            # Power bar (based on drag distance)
            dx = aim_current[0] - cue_ball.x
            dy = aim_current[1] - cue_ball.y
            dist = math.hypot(dx, dy)
            draw_power_bar(screen, min(1.0, dist / MAX_DRAG_DIST), font)

        draw_spin_widget(screen, spin_offset, font)

        if last_potted_time is not None and last_potted_text is not None:
            if total_time - last_potted_time < POT_MESSAGE_DURATION:
                draw_potted_message(screen, font, last_potted_text)
            else:
                last_potted_time = None
                last_potted_text = None

        draw_mouse_coords(screen, coord_font)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    run()
