import pygame
from typing import List, Tuple

from constants import (
    WINDOW_SIZE,
    BACKGROUND_COLOR,
    UI_TEXT_COLOR,
    UI_BG_COLOR,
    DEBUG_TABLE_RECT_COLOR,
    DEBUG_SEGMENT_COLOR,
    DEBUG_POCKET_COLOR,
    AIM_LINE_COLOR,
)
from entities import Ball, Pocket, RailSegment, Table


def draw_table(screen: pygame.Surface, table_image: pygame.Surface) -> None:
    """Draw the background and the table image."""
    screen.fill(BACKGROUND_COLOR)
    screen.blit(table_image, (0, 0))


def draw_playfield_debug(screen: pygame.Surface, table: Table) -> None:
    """Draw the physics rectangle so you can visually check the rails."""
    pygame.draw.rect(
        screen,
        DEBUG_TABLE_RECT_COLOR,
        pygame.Rect(
            table.left,
            table.top,
            table.width,
            table.height,
        ),
        width=2,
    )


def draw_pockets_debug(screen: pygame.Surface, pockets: List[Pocket]) -> None:
    """Draw simple circles where pot region is."""
    for pocket in pockets:
        pygame.draw.circle(
            screen,
            DEBUG_POCKET_COLOR,
            (int(pocket.x), int(pocket.y)),
            int(pocket.radius),
            width=0,
        )


def draw_rail_segments_debug(
    screen: pygame.Surface,
    segments: List[RailSegment],
) -> None:
    """Draw custom rail segments as lines for debugging jaws."""
    for segment in segments:
        pygame.draw.line(
            screen,
            DEBUG_SEGMENT_COLOR,
            (int(segment.x1), int(segment.y1)),
            (int(segment.x2), int(segment.y2)),
            width=3,
        )


def draw_calibration_points(
    screen: pygame.Surface,
    points: List[Tuple[int, int]],
) -> None:
    """Draw small crosses where you right-clicked."""
    for x, y in points:
        pygame.draw.line(screen, DEBUG_SEGMENT_COLOR,
                         (x - 5, y), (x + 5, y), 1)
        pygame.draw.line(screen, DEBUG_SEGMENT_COLOR,
                         (x, y - 5), (x, y + 5), 1)


def draw_ball(
    screen: pygame.Surface,
    ball: Ball,
    cueball_image: pygame.Surface,
) -> None:
    """Draw the cue ball sprite at the ball position."""
    rect = cueball_image.get_rect(center=(int(ball.x), int(ball.y)))
    screen.blit(cueball_image, rect)


def draw_aim_line(
    screen: pygame.Surface,
    start_pos: Tuple[int, int],
    current_pos: Tuple[int, int],
) -> None:
    """Draw the aiming line from cue ball to current mouse position."""
    pygame.draw.line(screen, AIM_LINE_COLOR, start_pos, current_pos, width=2)


def draw_potted_message(
    screen: pygame.Surface,
    font: pygame.font.Font,
    text: str,
) -> None:
    """Draw a short message at the top of the screen."""
    surf = font.render(text, True, UI_TEXT_COLOR)
    rect = surf.get_rect(midtop=(WINDOW_SIZE[0] // 2, 10))
    bg_rect = rect.inflate(20, 10)
    pygame.draw.rect(screen, UI_BG_COLOR, bg_rect)
    screen.blit(surf, rect)


def draw_mouse_coords(
    screen: pygame.Surface,
    font: pygame.font.Font,
) -> None:
    """Draw current mouse coordinates in pixels in the bottom-left corner."""
    mx, my = pygame.mouse.get_pos()
    text = f"({mx}, {my})"
    surf = font.render(text, True, UI_TEXT_COLOR)
    rect = surf.get_rect(bottomleft=(50, WINDOW_SIZE[1] - 50))
    bg_rect = rect.inflate(10, 4)
    pygame.draw.rect(screen, UI_BG_COLOR, bg_rect)
    screen.blit(surf, rect)
