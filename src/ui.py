import math
from typing import List, Tuple

import pygame

from constants import (
    BACKGROUND_COLOR,
    CUE_LENGTH_PX,
    CUE_THICKNESS_PX,
    CUE_TIP_GAP_PX,
    SPIN_DOT_RADIUS,
    SPIN_WIDGET_MARGIN,
    SPIN_WIDGET_RADIUS,
    WINDOW_SIZE,
)
from entities import Ball, Pocket, RailSegment, Table


def spin_widget_center() -> Tuple[int, int]:
    """Right-edge placement (matches your preference to keep it on the margin)."""
    return (
        WINDOW_SIZE[0] - SPIN_WIDGET_MARGIN - SPIN_WIDGET_RADIUS,
        WINDOW_SIZE[1] // 2,
    )


def draw_table(screen: pygame.Surface, table_image: pygame.Surface) -> None:
    screen.fill(BACKGROUND_COLOR)
    screen.blit(table_image, (0, 0))


def draw_playfield_debug(screen: pygame.Surface, table: Table) -> None:
    """Draw the physics rectangle so you can visually check the rails."""
    pygame.draw.rect(
        screen,
        (255, 0, 0),
        pygame.Rect(
            table.left,
            table.top,
            table.width,
            table.height,
        ),
        width=2,
    )


def draw_pockets_debug(screen: pygame.Surface, pockets: List[Pocket]) -> None:
    """Draw pockets as green circles."""
    for p in pockets:
        pygame.draw.circle(screen, (0, 255, 0), (int(p.x), int(p.y)), int(p.radius), width=2)


def draw_rail_segments_debug(screen: pygame.Surface, segments: List[RailSegment]) -> None:
    """Draw custom rail segments as magenta lines."""
    for s in segments:
        pygame.draw.line(
            screen,
            (255, 0, 255),
            (int(s.x1), int(s.y1)),
            (int(s.x2), int(s.y2)),
            width=3,
        )


def draw_calibration_points(
    screen: pygame.Surface,
    points: List[Tuple[int, int]],
) -> None:
    for i, (x, y) in enumerate(points):
        pygame.draw.circle(screen, (255, 255, 0), (x, y), 6)
        label = pygame.font.SysFont(None, 24).render(str(i + 1), True, (255, 255, 0))
        screen.blit(label, (x + 8, y - 8))


def draw_ball(
    screen: pygame.Surface,
    ball: Ball,
    cueball_image: pygame.Surface,
) -> None:
    rect = cueball_image.get_rect(center=(int(ball.x), int(ball.y)))
    screen.blit(cueball_image, rect)

    # Visible spin marker: project the tracked surface marker onto the screen.
    if ball.marker_z > 0.0:
        mx = ball.x + ball.marker_x * ball.radius
        my = ball.y + ball.marker_y * ball.radius
        pygame.draw.circle(screen, (30, 30, 30), (int(mx), int(my)), 6)
        pygame.draw.circle(screen, (200, 200, 200), (int(mx), int(my)), 6, width=1)


def draw_aim_line(
    screen: pygame.Surface,
    start: Tuple[int, int],
    end: Tuple[int, int],
) -> None:
    pygame.draw.line(screen, (255, 255, 255), start, end, width=2)


def draw_cue(
    screen: pygame.Surface,
    ball_pos: Tuple[float, float],
    mouse_pos: Tuple[int, int],
    pullback_px: float,
) -> None:
    """Draw a simple cue stick that follows the aim direction."""
    bx, by = ball_pos
    mx, my = mouse_pos

    dx = bx - mx
    dy = by - my
    dist = math.hypot(dx, dy)
    if dist <= 1e-6:
        return

    ux = dx / dist
    uy = dy / dist

    # Cue tip sits just behind the ball along the shot direction.
    tip_x = bx - ux * (CUE_TIP_GAP_PX + 1.0)
    tip_y = by - uy * (CUE_TIP_GAP_PX + 1.0)

    # Pull-back extends the cue away from the ball.
    length = float(CUE_LENGTH_PX) + 0.8 * float(pullback_px)
    butt_x = tip_x - ux * length
    butt_y = tip_y - uy * length

    pygame.draw.line(
        screen,
        (205, 180, 140),
        (int(butt_x), int(butt_y)),
        (int(tip_x), int(tip_y)),
        width=CUE_THICKNESS_PX,
    )

    # Cue tip accent
    pygame.draw.circle(screen, (30, 120, 200), (int(tip_x), int(tip_y)), 4)


def draw_spin_widget(
    screen: pygame.Surface,
    font: pygame.font.Font,
    spin_offset: Tuple[float, float],
) -> None:
    """Spin selector widget: (sx, sy) in [-1,1] inside the unit circle."""
    cx, cy = spin_widget_center()
    r = SPIN_WIDGET_RADIUS

    # Outer ball
    pygame.draw.circle(screen, (240, 240, 240), (cx, cy), r)
    pygame.draw.circle(screen, (40, 40, 40), (cx, cy), r, width=2)

    # Crosshair
    pygame.draw.line(screen, (80, 80, 80), (cx - r, cy), (cx + r, cy), width=1)
    pygame.draw.line(screen, (80, 80, 80), (cx, cy - r), (cx, cy + r), width=1)

    # Dot
    sx, sy = spin_offset
    dot_x = cx + int(sx * (r - 8))
    dot_y = cy + int(sy * (r - 8))
    pygame.draw.circle(screen, (220, 50, 50), (dot_x, dot_y), SPIN_DOT_RADIUS)

    # Label
    label = font.render("SPIN", True, (255, 255, 255))
    screen.blit(label, label.get_rect(center=(cx, cy - r - 18)))


def draw_potted_message(
    screen: pygame.Surface,
    font: pygame.font.Font,
    text: str,
) -> None:
    surf = font.render(text, True, (255, 255, 255))
    rect = surf.get_rect(center=(WINDOW_SIZE[0] // 2, 40))
    bg_rect = rect.inflate(20, 10)
    pygame.draw.rect(screen, (0, 0, 0), bg_rect)
    screen.blit(surf, rect)


def draw_mouse_coords(
    screen: pygame.Surface,
    font: pygame.font.Font,
) -> None:
    """Draw current mouse coordinates in pixels in the bottom-left corner."""
    mx, my = pygame.mouse.get_pos()
    text = f"({mx}, {my})"
    surf = font.render(text, True, (255, 255, 255))
    rect = surf.get_rect(bottomleft=(50, WINDOW_SIZE[1] - 50))
    bg_rect = rect.inflate(10, 4)
    pygame.draw.rect(screen, (0, 0, 0), bg_rect)
    screen.blit(surf, rect)
