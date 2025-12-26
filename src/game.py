import math
from typing import List, Optional, Tuple

import pygame

from constants import (
    FPS,
    MAX_PULLBACK_DIST,
    POCKET_RADIUS,
    POWER_SCALE,
    WINDOW_SIZE,
)
from entities import Ball, RailSegment, Table
from physics import (
    apply_cue_strike,
    apply_table_dynamics,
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
    draw_cursor_coordinates,
    draw_cue,
    draw_pockets,
    draw_rail_segments,
    draw_spin_widget,
    fill_background,
    is_point_in_spin_widget,
    load_images,
    spin_offset_from_mouse,
)


def _is_ball_at_rest(ball: Ball) -> bool:
    return (
        math.hypot(ball.vx, ball.vy) < 1.5
        and math.sqrt(ball.wx * ball.wx + ball.wy * ball.wy + ball.wz * ball.wz)
        < 0.25
    )


def run() -> None:
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Billiard Game (Single Ball + Spin)")
    clock = pygame.time.Clock()

    images = load_images()
    font = pygame.font.SysFont("Arial", 20)

    table = Table(left=172, right=1428, top=156, bottom=839)
    pockets = create_standard_pockets(table, POCKET_RADIUS)

    # A few short jaw segments near pockets (kept from your original project)
    segments: List[RailSegment] = [
        RailSegment(218, 210, 200, 236),
        RailSegment(220, 785, 200, 763),
        RailSegment(1381, 210, 1400, 236),
        RailSegment(1381, 785, 1400, 763),
    ]

    cue_ball = Ball(table.center_x, table.center_y)

    # Input state
    aiming: bool = False
    aim_pos: Tuple[int, int] = (int(cue_ball.x), int(cue_ball.y))
    dragging_spin: bool = False
    spin_offset: Tuple[float, float] = (0.0, 0.0)

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        # --- events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()

                # Spin widget interaction always wins
                if is_point_in_spin_widget(pos):
                    dragging_spin = True
                    spin_offset = spin_offset_from_mouse(pos)
                    continue

                # Aiming only allowed when the ball is essentially at rest
                if not _is_ball_at_rest(cue_ball):
                    continue

                if event.button == 1:
                    if not aiming:
                        aiming = True
                        aim_pos = pos
                    else:
                        # Second click: shoot
                        # Clamp pullback distance for predictable power
                        dx = cue_ball.x - pos[0]
                        dy = cue_ball.y - pos[1]
                        dist = math.hypot(dx, dy)
                        if dist > MAX_PULLBACK_DIST:
                            scale = MAX_PULLBACK_DIST / dist
                            pos = (int(cue_ball.x - dx * scale), int(cue_ball.y - dy * scale))

                        apply_cue_strike(
                            cue_ball,
                            aim_pos=pos,
                            power_scale=POWER_SCALE,
                            spin_offset=spin_offset,
                        )
                        aiming = False
                        # Reset spin after each shot (typical pool UX)
                        spin_offset = (0.0, 0.0)

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    dragging_spin = False

            elif event.type == pygame.MOUSEMOTION:
                pos = pygame.mouse.get_pos()
                if dragging_spin:
                    spin_offset = spin_offset_from_mouse(pos)
                elif aiming:
                    aim_pos = pos

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    aiming = False
                    dragging_spin = False

        # --- physics
        update_position(cue_ball, dt)
        apply_table_dynamics(cue_ball, dt)

        handle_wall_collision(cue_ball, table)
        handle_segment_collisions(cue_ball, segments)

        if is_ball_potted(cue_ball, pockets):
            reset_cue_ball(cue_ball, table)
            aiming = False
            dragging_spin = False
            spin_offset = (0.0, 0.0)

        # --- drawing
        fill_background(screen)
        screen.blit(images["table"], (0, 0))

        draw_spin_widget(screen, spin_offset)
        draw_ball(screen, cue_ball, images["cueball"])

        if aiming:
            draw_aim_line(screen, cue_ball, aim_pos)
            draw_cue(screen, cue_ball, aim_pos)

        draw_pockets(screen, tuple(pockets))
        draw_rail_segments(screen, tuple(segments))
        draw_cursor_coordinates(screen, font)

        pygame.display.flip()

    pygame.quit()
