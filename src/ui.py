import math
from typing import Dict, Tuple

import pygame

from constants import (
    BACKGROUND_COLOR,
    BALL_RADIUS,
    CUE_DRAW_LENGTH,
    CUE_TIP_GAP,
    CUEBALL_IMAGE_PATH,
    DEBUG_OVERLAYS,
    SHOW_CURSOR,
    SPIN_DOT_RADIUS,
    SPIN_WIDGET_MARGIN,
    SPIN_WIDGET_RADIUS,
    MAX_PULLBACK_DIST,
    TABLE_IMAGE_PATH,
    WINDOW_SIZE,
)
from entities import Ball, Pocket, RailSegment, Table


def load_images() -> Dict[str, pygame.Surface]:
    table_image = pygame.image.load(TABLE_IMAGE_PATH).convert_alpha()
    cueball_image = pygame.image.load(CUEBALL_IMAGE_PATH).convert_alpha()
    cueball_image = pygame.transform.smoothscale(
        cueball_image, (BALL_RADIUS * 2, BALL_RADIUS * 2)
    )
    return {"table": table_image, "cueball": cueball_image}


def draw_table(screen: pygame.Surface, table_image: pygame.Surface) -> None:
    screen.blit(table_image, (0, 0))


def draw_ball(screen: pygame.Surface, ball: Ball, cueball_image: pygame.Surface) -> None:
    r = ball.radius
    screen.blit(cueball_image, (ball.x - r, ball.y - r))

    # Visual spin marker (a dot on the surface). We project (mx,my,mz) -> (mx,my)
    # and draw only if it's on the visible hemisphere.
    if ball.mz > 0.0:
        dot_x = ball.x + r * ball.mx
        dot_y = ball.y - r * ball.my
        pygame.draw.circle(screen, (20, 20, 20), (int(dot_x), int(dot_y)), SPIN_DOT_RADIUS)


def draw_pockets(screen: pygame.Surface, pockets: Tuple[Pocket, ...]) -> None:
    if not DEBUG_OVERLAYS:
        return
    for pocket in pockets:
        pygame.draw.circle(screen, (0, 255, 255), (int(pocket.x), int(pocket.y)), int(pocket.radius), 2)


def draw_rail_segments(screen: pygame.Surface, segments: Tuple[RailSegment, ...]) -> None:
    if not DEBUG_OVERLAYS:
        return
    for seg in segments:
        pygame.draw.line(screen, (255, 0, 255), (seg.x1, seg.y1), (seg.x2, seg.y2), 3)


def draw_cursor_coordinates(screen: pygame.Surface, font: pygame.font.Font) -> None:
    if not SHOW_CURSOR:
        return
    x, y = pygame.mouse.get_pos()
    text = font.render(f"Cursor: ({x}, {y})", True, (255, 255, 255))
    screen.blit(text, (10, 10))


def spin_widget_center() -> Tuple[int, int]:
    cx = WINDOW_SIZE[0] - SPIN_WIDGET_MARGIN - SPIN_WIDGET_RADIUS
    cy = SPIN_WIDGET_MARGIN + SPIN_WIDGET_RADIUS
    return cx, cy


def is_point_in_spin_widget(pos: Tuple[int, int]) -> bool:
    cx, cy = spin_widget_center()
    px, py = pos
    return (px - cx) ** 2 + (py - cy) ** 2 <= SPIN_WIDGET_RADIUS ** 2


def spin_offset_from_mouse(pos: Tuple[int, int]) -> Tuple[float, float]:
    """Map mouse position to normalized spin offset in [-1,1]^2 within the widget."""
    cx, cy = spin_widget_center()
    px, py = pos
    dx = px - cx
    dy = py - cy
    r = float(SPIN_WIDGET_RADIUS)
    if dx == 0 and dy == 0:
        return (0.0, 0.0)
    mag = math.hypot(dx, dy)
    if mag > r:
        dx *= r / mag
        dy *= r / mag
    return (dx / r, dy / r)


def draw_spin_widget(screen: pygame.Surface, spin_offset: Tuple[float, float]) -> None:
    cx, cy = spin_widget_center()
    r = SPIN_WIDGET_RADIUS

    # Outer ball
    pygame.draw.circle(screen, (235, 235, 235), (cx, cy), r, 0)
    pygame.draw.circle(screen, (30, 30, 30), (cx, cy), r, 2)

    # Crosshair
    pygame.draw.line(screen, (50, 50, 50), (cx - r, cy), (cx + r, cy), 1)
    pygame.draw.line(screen, (50, 50, 50), (cx, cy - r), (cx, cy + r), 1)

    # Chosen hit point
    sx, sy = spin_offset
    dot_x = cx + int(sx * r)
    dot_y = cy + int(sy * r)
    pygame.draw.circle(screen, (0, 0, 0), (dot_x, dot_y), 6)
    pygame.draw.circle(screen, (255, 255, 255), (dot_x, dot_y), 6, 1)


def draw_aim_line(screen: pygame.Surface, ball: Ball, aim_pos: Tuple[int, int]) -> None:
    pygame.draw.line(screen, (255, 255, 255), (ball.x, ball.y), aim_pos, 2)


def draw_cue(screen: pygame.Surface, ball: Ball, aim_pos: Tuple[int, int]) -> None:
    """Draw a simple cue stick aligned with the shot direction."""
    cx, cy = ball.x, ball.y
    ax, ay = aim_pos

    dx = cx - ax
    dy = cy - ay
    dist = math.hypot(dx, dy)
    if dist <= 1e-6:
        return
    ux, uy = dx / dist, dy / dist

    # Cue tip sits slightly away from the ball
    tip_x = cx - ux * (ball.radius + CUE_TIP_GAP)
    tip_y = cy - uy * (ball.radius + CUE_TIP_GAP)

    # Pull-back distance increases cue length behind the ball
    pullback = min(dist, float(MAX_PULLBACK_DIST))
    end_x = tip_x - ux * (CUE_DRAW_LENGTH + pullback)
    end_y = tip_y - uy * (CUE_DRAW_LENGTH + pullback)

    # Shaft
    pygame.draw.line(screen, (180, 140, 90), (end_x, end_y), (tip_x, tip_y), 7)
    # Tip
    pygame.draw.line(
        screen,
        (235, 235, 235),
        (tip_x, tip_y),
        (tip_x - ux * 18, tip_y - uy * 18),
        5,
    )


def fill_background(screen: pygame.Surface) -> None:
    screen.fill(BACKGROUND_COLOR)
