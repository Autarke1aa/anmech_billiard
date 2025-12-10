import sys
from typing import List, Optional, Tuple

import pygame

from constants import (
    BALL_RADIUS,
    CUEBALL_IMAGE_PATH,
    DEBUG_OVERLAYS,
    FPS,
    FRICTION_COEFF,
    MIN_SPEED,
    POCKET_RADIUS,
    POWER_SCALE,
    SHOW_CURSOR,
    TABLE_BOTTOM,
    TABLE_LEFT,
    TABLE_RIGHT,
    TABLE_TOP,
    TABLE_IMAGE_PATH,
    WINDOW_SIZE,
)
from entities import Ball, RailSegment, Table
from physics import (
    apply_friction,
    compute_shot_velocity,
    create_standard_pockets,
    handle_segment_collisions,
    handle_wall_collision,
    is_ball_potted,
    reset_cue_ball,
    update_position,
)
from ui import (
    draw_aim_line,
    draw_ball,
    draw_calibration_points,
    draw_mouse_coords,
    draw_playfield_debug,
    draw_pockets_debug,
    draw_rail_segments_debug,
    draw_table,
    draw_potted_message,
)


def run() -> None:
    """Main game loop.

    Initializes Pygame, loads resources, creates table and cue ball, then runs
    the event / update / render loop until the user closes the window.
    """
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Billiard Game – rails & jaws")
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

    cue_ball = Ball(x=table.center_x, y=table.center_y, radius=BALL_RADIUS)
    pockets = create_standard_pockets(table, POCKET_RADIUS)

    rail_segments: List[RailSegment] = [
        # Jaws (rail segments) for all the pockets

        # MIDDLE POCKETS (top and bottom)
        # Top middle pocket
        RailSegment(736, 158, 749, 149),  # left jaw, top
        RailSegment(864, 158, 853, 151),  # right jaw, top

        # Bottom middle pocket
        RailSegment(736, 838, 750, 849),  # left jaw, bottom
        RailSegment(864, 838, 850, 849),  # right jaw, bottom

        # CORNER POCKETS
        # Top left corner pocket
        RailSegment(170, 216, 141, 194),  # left jaw
        RailSegment(238, 155, 218, 126),  # right jaw

        # Top right corner pocket
        RailSegment(1363, 155, 1382, 128),  # left jaw
        RailSegment(1427, 220, 1457, 192),  # right jaw

        # Bottom left corner pocket
        RailSegment(170, 780, 140, 805),  # left jaw
        RailSegment(242, 841, 218, 874),  # right jaw

        # Bottom right corner pocket
        RailSegment(1360, 840, 1380, 870),  # left jaw
        RailSegment(1427, 780, 1460, 807),  # right jaw
    ]

    aiming: bool = False
    aim_start: Optional[Tuple[int, int]] = None
    aim_current: Optional[Tuple[int, int]] = None

    last_potted_time: Optional[float] = None
    POT_MESSAGE_DURATION: float = 1.0

    # points where you right-clicked (for calibration)
    calibration_points: List[Tuple[int, int]] = []
    running = True
    total_time = 0.0

    while running:
        dt_ms = clock.tick(FPS)
        dt = dt_ms / 1000.0
        total_time += dt

        # EVENT HANDLING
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

                # LEFT CLICK: aiming
                if event.button == 1 and (cue_ball.vx, cue_ball.vy) == (0.0, 0.0):
                    mx, my = event.pos
                    aiming = True
                    aim_start = (int(cue_ball.x), int(cue_ball.y))
                    aim_current = (mx, my)

            elif event.type == pygame.MOUSEMOTION and aiming:
                aim_current = event.pos

            elif event.type == pygame.MOUSEBUTTONUP and aiming:
                if (
                    event.button == 1
                    and aim_start is not None
                    and aim_current is not None
                ):
                    vx, vy = compute_shot_velocity(
                        cue_ball_pos=(cue_ball.x, cue_ball.y),
                        aim_pos=aim_current,
                        power_scale=POWER_SCALE,
                    )
                    cue_ball.set_velocity(vx, vy)

                aiming = False
                aim_start = None
                aim_current = None

        # PHYSICS UPDATE
        if (cue_ball.vx, cue_ball.vy) != (0.0, 0.0):
            update_position(cue_ball, dt)
            apply_friction(cue_ball, FRICTION_COEFF, dt, MIN_SPEED)
            handle_wall_collision(cue_ball, table)
            handle_segment_collisions(cue_ball, rail_segments)

            # Check potting into any pocket
            if is_ball_potted(cue_ball, pockets):
                last_potted_time = total_time
                reset_cue_ball(cue_ball, table)

        # RENDER
        draw_table(screen, table_image)

        # DEBUG OVERLAYS
        if DEBUG_OVERLAYS:
            draw_playfield_debug(screen, table)
            draw_pockets_debug(screen, pockets)
            draw_rail_segments_debug(screen, rail_segments)
            draw_calibration_points(screen, calibration_points)

        draw_ball(screen, cue_ball, cueball_image)

        if aiming and aim_start is not None and aim_current is not None:
            draw_aim_line(screen, aim_start, aim_current)

        if last_potted_time is not None:
            if total_time - last_potted_time < POT_MESSAGE_DURATION:
                draw_potted_message(
                    screen,
                    font,
                    "Cue ball potted - reset to center",
                )
            else:
                last_potted_time = None

        # draw mouse coordinates overlay
        if SHOW_CURSOR:
            draw_mouse_coords(screen, coord_font)

        pygame.display.flip()

    pygame.quit()
    sys.exit()
