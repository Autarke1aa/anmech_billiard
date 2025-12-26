import sys
import math
from typing import Optional, Tuple, List

import pygame

from entities import Ball, Table, RailSegment
from physics import (
    apply_cue_spin_from_widget,
    apply_friction,
    compute_shot_velocity,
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
    FRICTION_COEFF,
    FPS,
    MIN_SPEED,
    POCKET_RADIUS,
    POWER_SCALE,
    SHOW_CURSOR,
    TABLE_BOTTOM,
    TABLE_IMAGE_PATH,
    TABLE_LEFT,
    TABLE_RIGHT,
    TABLE_TOP,
    WINDOW_SIZE,
    SPIN_WIDGET_RADIUS,
    MAX_PULLBACK_PX,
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
    draw_spin_widget,
    draw_table,
    draw_cue,
    spin_widget_center,
)


def _is_ball_at_rest(ball: Ball) -> bool:
    return (ball.vx, ball.vy) == (0.0, 0.0) and (ball.wx, ball.wy, ball.wz) == (0.0, 0.0)


def _in_spin_widget(pos: Tuple[int, int]) -> bool:
    cx, cy = spin_widget_center()
    mx, my = pos
    return (mx - cx) ** 2 + (my - cy) ** 2 <= SPIN_WIDGET_RADIUS ** 2


def _spin_offset_from_mouse(pos: Tuple[int, int]) -> Tuple[float, float]:
    cx, cy = spin_widget_center()
    mx, my = pos

    # keep dot inside the circle (reserve a small margin so it doesn't touch the rim)
    r = float(SPIN_WIDGET_RADIUS - 8)
    dx = (mx - cx) / r
    dy = (my - cy) / r

    mag = math.hypot(dx, dy)
    if mag > 1.0:
        dx /= mag
        dy /= mag
    return dx, dy


def run() -> None:
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Billiard Game – cue ball only (spin + realistic rails)")
    clock = pygame.time.Clock()

    # images
    try:
        table_image_raw = pygame.image.load(TABLE_IMAGE_PATH).convert()
    except pygame.error as exc:
        print(f"Could not load table image '{TABLE_IMAGE_PATH}': {exc}")
        pygame.quit()
        sys.exit(1)

    table_image = pygame.transform.smoothscale(table_image_raw, WINDOW_SIZE)

    try:
        cueball_raw = pygame.image.load(CUEBALL_IMAGE_PATH).convert_alpha()
    except pygame.error as exc:
        print(f"Could not load cueball image '{CUEBALL_IMAGE_PATH}': {exc}")
        pygame.quit()
        sys.exit(1)

    cueball_image = pygame.transform.smoothscale(
        cueball_raw,
        (BALL_RADIUS * 2, BALL_RADIUS * 2),
    )

    font = pygame.font.SysFont(None, 28)
    coord_font = pygame.font.SysFont(None, 22)  # for mouse coordinates

    table = Table(
        left=TABLE_LEFT,
        right=TABLE_RIGHT,
        top=TABLE_TOP,
        bottom=TABLE_BOTTOM,
    )

    pockets = create_standard_pockets(table, POCKET_RADIUS)

    # Rail segments describing pocket jaws (kept from your current calibration)
    rail_segments: List[RailSegment] = [
        # MIDDLE POCKETS
        # Top middle
        RailSegment(736, 155, 750, 146),  # left jaw
        RailSegment(864, 156, 850, 145),  # right jaw
        # Bottom middle
        RailSegment(736, 838, 750, 849),  # left jaw, bottom
        RailSegment(864, 838, 850, 849),  # right jaw, bottom

        # CORNER POCKETS
        # Top left
        RailSegment(170, 216, 141, 194),  # left jaw
        RailSegment(238, 155, 218, 126),  # right jaw

        # Top right
        RailSegment(1363, 155, 1382, 128),  # left jaw
        RailSegment(1427, 220, 1457, 192),  # right jaw

        # Bottom left
        RailSegment(170, 780, 140, 805),  # left jaw
        RailSegment(242, 841, 218, 874),  # right jaw

        # Bottom right
        RailSegment(1362, 841, 1382, 874),  # left jaw
        RailSegment(1427, 780, 1457, 805),  # right jaw
    ]

    # One cue ball only
    cue_ball = Ball(x=table.center_x, y=table.center_y)

    # Aiming + spin UI state
    aiming: bool = False
    aim_current: Optional[Tuple[int, int]] = None
    spin_dragging: bool = False
    spin_offset: Tuple[float, float] = (0.0, 0.0)

    # Optional calibration clicks
    calibration_points: List[Tuple[int, int]] = []

    last_potted_time: Optional[float] = None
    POT_MESSAGE_DURATION: float = 1.0

    total_time = 0.0
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        total_time += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                # RIGHT CLICK: calibration point
                if event.button == 3:
                    x, y = event.pos
                    calibration_points.append((x, y))
                    print(f"CALIBRATION CLICK at (x={x}, y={y})")
                    continue

                # LEFT CLICK: either spin widget drag or aiming
                if event.button == 1 and _is_ball_at_rest(cue_ball):
                    if _in_spin_widget(event.pos):
                        spin_dragging = True
                        spin_offset = _spin_offset_from_mouse(event.pos)
                        continue

                    aiming = True
                    aim_current = event.pos

            elif event.type == pygame.MOUSEMOTION:
                if spin_dragging:
                    spin_offset = _spin_offset_from_mouse(event.pos)
                elif aiming:
                    aim_current = event.pos

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    if spin_dragging:
                        spin_dragging = False
                        continue

                    if aiming and aim_current is not None and _is_ball_at_rest(cue_ball):
                        vx, vy = compute_shot_velocity(
                            cue_ball_pos=cue_ball.position,
                            aim_pos=aim_current,
                            power_scale=POWER_SCALE,
                        )
                        cue_ball.set_velocity(vx, vy)
                        apply_cue_spin_from_widget(cue_ball, spin_offset, (vx, vy))

                        # Your preferred behaviour: reset spin to center after every shot.
                        spin_offset = (0.0, 0.0)

                    aiming = False
                    aim_current = None

        # physics update
        if (cue_ball.vx, cue_ball.vy) != (0.0, 0.0) or (cue_ball.wx, cue_ball.wy, cue_ball.wz) != (0.0, 0.0):
            update_position(cue_ball, dt)

            if is_ball_potted(cue_ball, pockets):
                reset_cue_ball(cue_ball, table)
                last_potted_time = total_time
            else:
                # collide with axis-aligned main rails (with openings)
                handle_wall_collision(cue_ball, table)
                # collide with pocket jaws (segments)
                handle_segment_collisions(cue_ball, rail_segments)
                # table friction + spin evolution
                apply_friction(cue_ball, FRICTION_COEFF, dt, MIN_SPEED)

        # drawing
        draw_table(screen, table_image)

        # DEBUG OVERLAYS
        if DEBUG_OVERLAYS:
            draw_playfield_debug(screen, table)
            draw_pockets_debug(screen, pockets)
            draw_rail_segments_debug(screen, rail_segments)
            draw_calibration_points(screen, calibration_points)

        # Cue + aim (mouse is the cue butt). Draw behind the ball while aiming.
        if aiming and aim_current is not None:
            bx, by = cue_ball.position
            mx, my = aim_current
            pullback = min(math.hypot(bx - mx, by - my), float(MAX_PULLBACK_PX))
            draw_cue(screen, (bx, by), aim_current, pullback)
            draw_aim_line(screen, (int(bx), int(by)), aim_current)

        draw_ball(screen, cue_ball, cueball_image)

        # Spin widget on right edge
        draw_spin_widget(screen, font, spin_offset)

        # pot message
        if last_potted_time is not None and total_time - last_potted_time < POT_MESSAGE_DURATION:
            draw_potted_message(screen, font, "Cue ball potted – respawned")

        # draw mouse coordinates overlay
        if SHOW_CURSOR:
            draw_mouse_coords(screen, coord_font)

        pygame.display.flip()

    pygame.quit()
    sys.exit()
