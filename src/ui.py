import pygame



from entities import *
from constants import *
from physics import *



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
    """Draw simple black circles where pot region is."""
    for p in pockets:
        pygame.draw.circle(
            screen,
            (0, 0, 0),
            (int(p.x), int(p.y)),
            int(p.radius),
            width=0,
        )


def draw_rail_segments_debug(
    screen: pygame.Surface,
    segments: List[RailSegment],
) -> None:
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
    """Draw small crosses where you right-clicked."""
    for x, y in points:
        pygame.draw.line(screen, (255, 0, 255), (x - 5, y), (x + 5, y), 1)
        pygame.draw.line(screen, (255, 0, 255), (x, y - 5), (x, y + 5), 1)


def draw_ball(
    screen: pygame.Surface,
    ball: Ball,
    cueball_image: pygame.Surface,
) -> None:
    rect = cueball_image.get_rect(center=(int(ball.x), int(ball.y)))
    screen.blit(cueball_image, rect)


def draw_aim_line(
    screen: pygame.Surface,
    start_pos: Tuple[int, int],
    current_pos: Tuple[int, int],
) -> None:
    pygame.draw.line(screen, (255, 255, 0), start_pos, current_pos, width=2)


def draw_potted_message(
    screen: pygame.Surface,
    font: pygame.font.Font,
    text: str,
) -> None:
    surf = font.render(text, True, (255, 255, 255))
    rect = surf.get_rect(midtop=(WINDOW_SIZE[0] // 2, 10))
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