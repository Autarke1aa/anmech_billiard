import pygame
import math


from entities import *
from constants import *
from physics import *

MASS_OFFSET_COLOR = (85, 220, 215)


class MassOffsetSlider:
    """Adjust a ball's center-of-mass displacement relative to its radius."""

    def __init__(self, ball: Ball, label: str, bounds: pygame.Rect) -> None:
        self.ball = ball
        self.label = label
        self.bounds = bounds
        self.max_offset = ball.radius * MAX_MASS_OFFSET_RATIO
        self.track = bounds.inflate(-28, 0)

    def set_from_mouse(self, x: int) -> None:
        fraction = (x - self.track.left) / self.track.width
        self.ball.mass_offset = self.max_offset * max(0.0, min(1.0, fraction))

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        pygame.draw.rect(screen, (19, 26, 27), self.bounds, border_radius=8)
        pygame.draw.rect(screen, (100, 112, 113), self.bounds, width=1, border_radius=8)
        radius_fraction = self.ball.mass_offset / self.ball.radius
        label = font.render(
            f"{self.label} COM offset  {radius_fraction:.1%} of radius",
            True,
            (245, 245, 245),
        )
        screen.blit(label, (self.track.left, self.bounds.top + 8))

        y = self.bounds.bottom - 14
        left, right = self.track.left, self.track.right
        thumb = round(left + self.track.width * self.ball.mass_offset / self.max_offset)
        pygame.draw.line(screen, (100, 112, 113), (left, y), (right, y), 4)
        pygame.draw.line(screen, MASS_OFFSET_COLOR, (left, y), (thumb, y), 4)
        pygame.draw.circle(screen, MASS_OFFSET_COLOR, (thumb, y), 7)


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
    """Draw the cue ball procedurally with a rotating marker dot.

    Using a plain cue-ball sprite makes spin invisible. Here we draw a
    simple shaded circle and project a small surface-marker dot that
    moves according to the ball's angular velocity (see physics._update_marker).
    """

    cx, cy = int(ball.x), int(ball.y)
    R = int(ball.radius)

    # Base ball

    base = getattr(ball, "color", (245, 245, 245))

    # Subtle highlight derived from the base color (fake lighting)
    highlight = (
        int(base[0] + (255 - base[0]) * 0.35),
        int(base[1] + (255 - base[1]) * 0.35),
        int(base[2] + (255 - base[2]) * 0.35),
    )

    # Base ball
    pygame.draw.circle(screen, base, (cx, cy), R)

    hx = cx - max(2, R // 3)
    hy = cy - max(2, R // 3)
    pygame.draw.circle(screen, highlight, (hx, hy), max(2, R // 3))

    # Spin marker dot (projected unit vector on sphere)
    mx = getattr(ball, "marker_x", 0.0)
    my = getattr(ball, "marker_y", 0.0)
    mz = getattr(ball, "marker_z", 1.0)

    # In a top-down render we only "see" the front hemisphere (mz > 0).
    # When it goes behind, we either hide it or draw it faintly.
    dx = int(mx * R)
    dy = int(my * R)

    # Size/visibility depends on depth (mz)
    if mz >= 0.0:
        dot_r = max(2, int(R * (0.10 + 0.06 * mz)))
        color = (220, 60, 60)
        pygame.draw.circle(screen, color, (cx + dx, cy + dy), dot_r)
    else:
        # Draw a faint "back" marker so the user can still read spin direction.
        dot_r = max(2, int(R * 0.08))
        pygame.draw.circle(screen, (140, 140, 140), (cx + dx, cy + dy), dot_r)

    if ball.mass_offset:
        offset_x, offset_y, offset_z = ball.mass_offset_vector
        # Use the same height scale across slider settings.
        max_height = ball.radius * MAX_MASS_OFFSET_RATIO
        height = max(-1.0, min(1.0, offset_z / max_height))
        depth = (1.0 - height) / 2
        brightness = 1.0 - 0.45 * depth
        color = tuple(round(channel * brightness) for channel in MASS_OFFSET_COLOR)
        center = (round(ball.x + offset_x), round(ball.y + offset_y))
        outline = (25, 25, 25) if sum(base) >= 384 else (215, 215, 215)
        pygame.draw.circle(screen, outline, center, 4)
        pygame.draw.circle(screen, color, center, 3)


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


def spin_widget_center() -> Tuple[int, int]:
    """Right-margin placement for the spin selector."""
    cx = WINDOW_SIZE[0] - SPIN_WIDGET_MARGIN - SPIN_WIDGET_RADIUS
    cy = WINDOW_SIZE[1] // 2
    return cx, cy


def draw_spin_widget(
    screen: pygame.Surface,
    spin_offset: Tuple[float, float],
    font: pygame.font.Font,
) -> None:
    """Draw the small cue-ball spin selector.

    spin_offset is normalized in [-1, 1] for both axes.
    x: left/right english
    y: topspin/backspin (up=top, down=back)
    """
    cx, cy = spin_widget_center()
    R = SPIN_WIDGET_RADIUS

    # Outer circle
    pygame.draw.circle(screen, (245, 245, 245), (cx, cy), R)
    pygame.draw.circle(screen, (40, 40, 40), (cx, cy), R, 2)

    # Crosshair
    pygame.draw.line(screen, (120, 120, 120), (cx - R, cy), (cx + R, cy), 1)
    pygame.draw.line(screen, (120, 120, 120), (cx, cy - R), (cx, cy + R), 1)

    # Limit dot inside circle
    sx, sy = spin_offset
    sx = max(-1.0, min(1.0, sx))
    sy = max(-1.0, min(1.0, sy))
    # Keep inside radius
    dot_x = cx + int(sx * (R - 10))
    dot_y = cy - int(sy * (R - 10))  # screen y grows downward

    pygame.draw.circle(screen, (220, 40, 40), (dot_x, dot_y), 6)
    pygame.draw.circle(screen, (0, 0, 0), (dot_x, dot_y), 6, 1)

    # Label
    label = font.render("SPIN", True, (255, 255, 255))
    screen.blit(label, label.get_rect(midtop=(cx, cy + R + 8)))


def spin_widget_hit_test(pos: Tuple[int, int]) -> bool:
    """Return True if pos is inside the spin selector circle."""
    x, y = pos
    cx, cy = spin_widget_center()
    dx = x - cx
    dy = y - cy
    return (dx * dx + dy * dy) <= (SPIN_WIDGET_RADIUS * SPIN_WIDGET_RADIUS)


def spin_offset_from_mouse(pos: Tuple[int, int]) -> Tuple[float, float]:
    """Convert mouse pos to normalized spin offset in [-1,1]."""
    x, y = pos
    cx, cy = spin_widget_center()
    R = float(SPIN_WIDGET_RADIUS - 10)
    dx = (x - cx) / R
    dy = (cy - y) / R  # invert y
    # Clamp to unit disk
    r2 = dx * dx + dy * dy
    if r2 > 1.0:
        r = math.sqrt(r2)
        dx /= r
        dy /= r
    return (dx, dy)


def draw_cue_stick(
    screen: pygame.Surface,
    cue_ball: Ball,
    aim_current: Tuple[int, int],
) -> None:
    """Draw a simple cue stick aligned with the aim line."""
    bx, by = cue_ball.x, cue_ball.y
    mx, my = aim_current
    dx = mx - bx
    dy = my - by
    dist = math.hypot(dx, dy)
    if dist < 1.0:
        return
    ux = dx / dist
    uy = dy / dist

    # Cue is drawn behind the ball (opposite direction)
    back_len = 220
    tip_gap = cue_ball.radius + 6
    x1 = bx - ux * (back_len + tip_gap)
    y1 = by - uy * (back_len + tip_gap)
    x2 = bx - ux * tip_gap
    y2 = by - uy * tip_gap

    pygame.draw.line(screen, (175, 140, 90),
                     (int(x1), int(y1)), (int(x2), int(y2)), 10)
    pygame.draw.line(screen, (70, 50, 30), (int(x1), int(y1)),
                     (int(x2), int(y2)), 2)
    # Tip
    pygame.draw.circle(screen, (240, 240, 240), (int(x2), int(y2)), 6)
    pygame.draw.circle(screen, (30, 30, 30), (int(x2), int(y2)), 6, 1)


def draw_power_bar(
    screen: pygame.Surface,
    power_ratio: float,
    font: pygame.font.Font,
) -> None:
    """Draw a compact power indicator near the bottom-left."""
    power_ratio = max(0.0, min(1.0, power_ratio))
    x = POWER_BAR_MARGIN
    y = WINDOW_SIZE[1] - POWER_BAR_MARGIN - POWER_BAR_HEIGHT - 18

    pygame.draw.rect(screen, (30, 30, 30),
                     (x, y, POWER_BAR_WIDTH, POWER_BAR_HEIGHT), 2)
    fill_w = int(POWER_BAR_WIDTH * power_ratio)
    pygame.draw.rect(screen, (220, 40, 40), (x, y, fill_w, POWER_BAR_HEIGHT))

    label = font.render("POWER", True, (240, 240, 240))
    screen.blit(label, (x, y - 18))
