import pygame
import math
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
    CUE_OFFSET,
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


def draw_object_ball(
    screen: pygame.Surface,
    ball: Ball,
    image: pygame.Surface,
) -> None:
    """Draw an object-ball sprite at the ball position."""
    rect = image.get_rect(center=(int(ball.x), int(ball.y)))
    screen.blit(image, rect)


def draw_cue(
    screen: pygame.Surface,
    cue_image: pygame.Surface,
    cue_ball: Ball,
    angle: float,
    power: float,
    max_power: float
) -> None:
    """Draw the cue stick image behind the cue ball.

    Parameters:
    - angle: aiming angle in radians
    - power: current shot power (affects cue position)
    - max_power: maximum power for normalization
    """
    # Calculating cue position
    # Cue moves when making the shot power bigger
    offset_distance = CUE_OFFSET + (power / max_power) * 125

    # Coordinates of the rear point on the cue
    cue_x = cue_ball.x - math.cos(angle) * offset_distance
    cue_y = cue_ball.y - math.sin(angle) * offset_distance

    # Rotate the cue
    rotated_cue = pygame.transform.rotate(cue_image, -angle * 180 / math.pi)

    # Gets the rect of the cue and center it
    cue_rect = rotated_cue.get_rect(center=(int(cue_x), int(cue_y)))

    screen.blit(rotated_cue, cue_rect)


def draw_power_indicator(
    screen: pygame.Surface,
    font: pygame.font.Font,
    current_power: float,
    min_power: float,
    max_power: float
) -> None:
    """Draw a power indicator bar at the bottom of the screen."""
    # Setting the width of the indicator
    bar_width = 200
    bar_height = 20
    bar_x = (WINDOW_SIZE[0] - bar_width) // 2
    bar_y = WINDOW_SIZE[1] - 50

    fill_ratio = (current_power - min_power) / (max_power - min_power)
    fill_width = int(bar_width * fill_ratio)

    # Drawing the back image of the indicator
    pygame.draw.rect(
        screen,
        (50, 50, 50),  # dark grey
        pygame.Rect(bar_x, bar_y, bar_width, bar_height)
    )

    # Filling the indicator (from green to red)
    color_r = int(255 * fill_ratio)
    color_g = int(255 * (1 - fill_ratio))
    pygame.draw.rect(
        screen,
        (color_r, color_g, 0),
        pygame.Rect(bar_x, bar_y, fill_width, bar_height)
    )

    pygame.draw.rect(
        screen,
        UI_TEXT_COLOR,
        pygame.Rect(bar_x, bar_y, bar_width, bar_height),
        width=2
    )

    # Text
    power_text = f"Power: {int(current_power // 100)}"
    text_surf = font.render(power_text, True, UI_TEXT_COLOR)
    text_rect = text_surf.get_rect(center=(WINDOW_SIZE[0] // 2, bar_y - 15))
    screen.blit(text_surf, text_rect)


def draw_info_button(
    screen: pygame.Surface,
    font: pygame.font.Font,
    rect: pygame.Rect,
    is_open: bool,
) -> None:
    """Draw a small INFO/CLOSE button in the bottom-left corner."""
    label = "INFO" if not is_open else "CLOSE"

    pygame.draw.rect(screen, UI_BG_COLOR, rect)
    pygame.draw.rect(screen, UI_TEXT_COLOR, rect, width=2)

    text_surf = font.render(label, True, UI_TEXT_COLOR)
    text_rect = text_surf.get_rect(center=rect.center)
    screen.blit(text_surf, text_rect)


def draw_info_panel(
    screen: pygame.Surface,
    font: pygame.font.Font,
) -> None:
    """Draw a small panel with game information above the info button."""
    lines = [
        "How to play:",
        "• Mouse: Aim.",
        "• Wheel: Adjust Power.",
        "• Click: Shoot.",
    ]

    padding = 10
    line_surfs = [font.render(line, True, UI_TEXT_COLOR) for line in lines]
    max_width = max(s.get_width() for s in line_surfs)
    total_height = sum(s.get_height()
                       for s in line_surfs) + 4 * (len(lines) - 1)

    panel_width = max_width + 2 * padding
    panel_height = total_height + 2 * padding

    # Bottom-left panel, above the button
    panel_x = 20
    panel_y = WINDOW_SIZE[1] - 60 - panel_height - 10
    panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)

    pygame.draw.rect(screen, UI_BG_COLOR, panel_rect)
    pygame.draw.rect(screen, UI_TEXT_COLOR, panel_rect, width=2)

    y = panel_rect.top + padding
    for surf in line_surfs:
        rect = surf.get_rect(left=panel_rect.left + padding, top=y)
        screen.blit(surf, rect)
        y += surf.get_height() + 4


def draw_achievement(
    screen: pygame.Surface,
    font: pygame.font.Font,
    player: int,
    achievement_name: str,
    achievement_desc: str,
    progress: float
) -> None:
    """Рисует плашку достижения, всплывающую сверху экрана."""
    
    # Table parameters
    width = 400
    height = 80
    x = (WINDOW_SIZE[0] - width) // 2
    y = int(-height + progress * (height + 20))  # Appearance animation
    
    # Colors
    bg_color = (30, 30, 40, 230)
    border_color = (255, 215, 0, 255)
    title_color = (255, 215, 0, 255)
    text_color = (255, 255, 255, 255)
    player_color = (100, 200, 255, 255)
    
    achievement_surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    pygame.draw.rect(achievement_surface, bg_color, (0, 0, width, height), 
                     border_radius=10)
    pygame.draw.rect(achievement_surface, border_color, (0, 0, width, height), 
                     width=3, border_radius=10)
    
    # Achivement text
    title_font = pygame.font.SysFont(None, 32, bold=True)
    desc_font = pygame.font.SysFont(None, 24)
    player_font = pygame.font.SysFont(None, 28, bold=True)
    
    # Title
    title_text = f"Достижение разблокировано!"
    title_surf = title_font.render(title_text, True, title_color)
    title_rect = title_surf.get_rect(center=(width // 2, 25))
    achievement_surface.blit(title_surf, title_rect)
    
    # Achivement name
    name_surf = player_font.render(achievement_name, True, player_color)
    name_rect = name_surf.get_rect(center=(width // 2, 50))
    achievement_surface.blit(name_surf, name_rect)
    
    # Description
    desc_surf = desc_font.render(achievement_desc, True, text_color)
    desc_rect = desc_surf.get_rect(center=(width // 2, 70))
    achievement_surface.blit(desc_surf, desc_rect)
    
    # Player
    player_text = f"Игрок {player + 1}"
    player_surf = desc_font.render(player_text, True, player_color)
    player_rect = player_surf.get_rect(topright=(width - 15, 10))
    achievement_surface.blit(player_surf, player_rect)
    
    screen.blit(achievement_surface, (x, y))
