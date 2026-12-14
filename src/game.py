import sys
import math
from typing import Optional, Tuple, List

import pygame

from entities import Ball, RailSegment, Table
from physics import (
    apply_friction,
    create_standard_pockets,
    handle_segment_collisions,
    handle_ball_ball_collisions,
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
    MAX_PHYSICS_STEP,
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
    REPOSITION_SPEED,
)
from ui import (
    MassOffsetSlider,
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
    mult = TOP_BACK_GAIN * sy
    cue_ball.wx = wx_roll * mult
    cue_ball.wy = wy_roll * mult

    # sx: side spin about z
    cue_ball.wz = -SIDE_SPIN_GAIN * sx * (v / R)




def _is_ball_stopped(ball: Ball) -> bool:
    return (
        (ball.vx, ball.vy) == (0.0, 0.0)
        and ball.wx == 0.0
        and ball.wy == 0.0
        and ball.wz == 0.0
    )


def _all_balls_stopped(balls: List[Ball]) -> bool:
    return all(_is_ball_stopped(b) for b in balls)


def _clamp_ball_to_table(ball: Ball, table: Table) -> None:
    R = float(ball.radius)
    ball.x = max(table.left + R, min(table.right - R, ball.x))
    ball.y = max(table.top + R, min(table.bottom - R, ball.y))


def _try_move_ball(
    ball: Ball,
    dx: float,
    dy: float,
    table: Table,
    pockets,
    other_ball: Ball,
) -> None:
    if dx == 0.0 and dy == 0.0:
        return

    old_x, old_y = ball.x, ball.y
    ball.x += dx
    ball.y += dy
    _clamp_ball_to_table(ball, table)

    # Prevent overlap with the other ball
    min_dist = float(ball.radius + other_ball.radius) + 1.0
    if math.hypot(ball.x - other_ball.x, ball.y - other_ball.y) < min_dist:
        ball.x, ball.y = old_x, old_y
        return

    # Prevent placing the ball inside a pocket
    for p in pockets:
        if math.hypot(ball.x - p.x, ball.y - p.y) < float(ball.radius + p.radius) + 1.0:
            ball.x, ball.y = old_x, old_y
            return

    ball.reset_motion()


def _respot_object_ball(
    ball: Ball,
    table: Table,
    pockets,
    avoid_ball: Ball,
) -> None:
    """Place the object ball on the right side of the table, avoiding pockets/overlaps."""
    x0 = table.center_x + table.width * 0.25
    y0 = table.center_y

    # Try a few vertical offsets to avoid overlaps/pockets.
    offsets = [0.0, 2.2 * ball.radius, -2.2 * ball.radius, 4.4 * ball.radius, -4.4 * ball.radius]
    for off in offsets:
        ball.x = x0
        ball.y = y0 + off
        _clamp_ball_to_table(ball, table)

        ok = True
        if math.hypot(ball.x - avoid_ball.x, ball.y - avoid_ball.y) < float(ball.radius + avoid_ball.radius) + 1.0:
            ok = False

        if ok:
            for p in pockets:
                if math.hypot(ball.x - p.x, ball.y - p.y) < float(ball.radius + p.radius) + 2.0:
                    ok = False
                    break

        if ok:
            break

    ball.reset_motion()

def run() -> None:
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Billiard – two-ball practice (spin + rails)")
    clock = pygame.time.Clock()

    # images
    table_image = _load_and_scale(TABLE_IMAGE_PATH, WINDOW_SIZE, alpha=False)
    cueball_image = _load_and_scale(
        CUEBALL_IMAGE_PATH, (BALL_RADIUS * 2, BALL_RADIUS * 2), alpha=True)

    font = pygame.font.SysFont(None, 28)
    coord_font = pygame.font.SysFont(None, 22)

    # Table and objects
    table = Table(TABLE_LEFT, TABLE_RIGHT, TABLE_TOP, TABLE_BOTTOM)
    cue_ball = Ball(x=table.center_x, y=table.center_y, radius=BALL_RADIUS)
    pockets = create_standard_pockets(table, POCKET_RADIUS)
    # Black object ball (with a spin marker dot, same as the cue ball)
    object_ball = Ball(
        x=table.center_x + table.width * 0.25,
        y=table.center_y,
        radius=BALL_RADIUS,
        color=(25, 25, 25),
    )
    _respot_object_ball(object_ball, table, pockets, avoid_ball=cue_ball)

    balls = [cue_ball, object_ball]
    reposition_controls = (
        (cue_ball, object_ball, (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN)),
        (object_ball, cue_ball, (pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s)),
    )
    slider_width = 320
    slider_height = 52
    slider_y = WINDOW_SIZE[1] - slider_height - 16
    midpoint = WINDOW_SIZE[0] // 2
    mass_sliders = (
        MassOffsetSlider(
            cue_ball, "Cue ball",
            pygame.Rect(midpoint - slider_width - 8, slider_y, slider_width, slider_height),
        ),
        MassOffsetSlider(
            object_ball, "Object ball",
            pygame.Rect(midpoint + 8, slider_y, slider_width, slider_height),
        ),
    )
    dragged_slider: Optional[MassOffsetSlider] = None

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
        pressed_keys = set()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                pressed_keys.add(event.key)
                # Practice reset: respot both balls immediately
                if event.key == pygame.K_n:
                    reset_cue_ball(cue_ball, table)
                    _respot_object_ball(object_ball, table, pockets, avoid_ball=cue_ball)
                    # Cancel any aiming / UI drag state
                    aiming = False
                    aim_start = None
                    aim_current = None
                    dragging_spin = False
                    dragged_slider = None
                    spin_offset = (0.0, 0.0)

                    last_potted_time = total_time
                    last_potted_text = "Balls respotted"
                    continue

            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Right-click calibration
                if event.button == 3:
                    x, y = event.pos
                    calibration_points.append((x, y))
                    print(f"CALIBRATION CLICK at (x={x}, y={y})")
                    continue

                if event.button == 1:
                    dragged_slider = next(
                        (slider for slider in mass_sliders if slider.bounds.collidepoint(event.pos)),
                        None,
                    )
                    if dragged_slider is not None:
                        dragged_slider.set_from_mouse(event.pos[0])
                        continue

                    # Spin widget grab has priority
                    if spin_widget_hit_test(event.pos):
                        dragging_spin = True
                        spin_offset = spin_offset_from_mouse(event.pos)
                        continue

                    # Aiming starts only when the ball is at rest
                    if _all_balls_stopped(balls):
                        aiming = True
                        aim_start = (int(cue_ball.x), int(cue_ball.y))
                        aim_current = event.pos

            elif event.type == pygame.MOUSEMOTION:
                if dragged_slider is not None:
                    dragged_slider.set_from_mouse(event.pos[0])
                elif dragging_spin:
                    spin_offset = spin_offset_from_mouse(event.pos)
                elif aiming:
                    aim_current = event.pos

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    if dragged_slider is not None:
                        dragged_slider.set_from_mouse(event.pos[0])
                        dragged_slider = None
                        continue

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


        # ---------------- Stop and reposition balls ----------------
        move_keys = set()
        if not aiming and not dragging_spin and dragged_slider is None:
            keys = pygame.key.get_pressed()
            move_keys = {
                key
                for _, _, directions in reposition_controls
                for key in directions
                if keys[key] or key in pressed_keys
            }
            if move_keys:
                for ball in balls:
                    if ball.mass_offset:
                        ball.reset_motion()
                    else:
                        ball.set_velocity(0.0, 0.0)
                        ball.set_spin(0.0, 0.0, 0.0)

                step = REPOSITION_SPEED * dt
                for ball, other_ball, (left, right, up, down) in reposition_controls:
                    dx = step * ((right in move_keys) - (left in move_keys))
                    dy = step * ((down in move_keys) - (up in move_keys))
                    _try_move_ball(ball, dx, dy, table, pockets, other_ball)

        # ---------------- Physics ----------------
        physics_active = any(b.mass_offset or not _is_ball_stopped(b) for b in balls)
        if physics_active and not aiming and not move_keys:
            substeps = max(1, math.ceil(dt / MAX_PHYSICS_STEP))
            step_dt = dt / substeps
            for _ in range(substeps):
                for b in balls:
                    update_position(b, step_dt)

                handle_ball_ball_collisions(balls)

                for b in balls:
                    if is_ball_potted(b, pockets):
                        if b is cue_ball:
                            reset_cue_ball(cue_ball, table)
                            last_potted_text = "Cue ball potted — respotted"
                        else:
                            _respot_object_ball(object_ball, table, pockets, avoid_ball=cue_ball)
                            last_potted_text = "Object ball potted — respotted"
                        last_potted_time = total_time
                        continue

                    handle_wall_collision(b, table)
                    handle_segment_collisions(b, rail_segments)
                    if b.mass_offset or not _is_ball_stopped(b):
                        apply_friction(b, 0.0, step_dt, MIN_SPEED)

        # ---------------- Draw ----------------
        draw_table(screen, table_image)

        if DEBUG_OVERLAYS:
            draw_playfield_debug(screen, table)
            draw_pockets_debug(screen, pockets)
            draw_rail_segments_debug(screen, rail_segments)
            draw_calibration_points(screen, calibration_points)

        draw_ball(screen, object_ball, cueball_image)
        draw_ball(screen, cue_ball, cueball_image)

        if aiming and aim_start is not None and aim_current is not None:
            draw_aim_line(screen, aim_start, aim_current)

            # Power bar (based on drag distance)
            dx = aim_current[0] - cue_ball.x
            dy = aim_current[1] - cue_ball.y
            dist = math.hypot(dx, dy)
            draw_power_bar(screen, min(1.0, dist / MAX_DRAG_DIST), font)

        draw_spin_widget(screen, spin_offset, font)
        for slider in mass_sliders:
            slider.draw(screen, coord_font)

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
