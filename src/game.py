import sys
import pygame
import math
from typing import Optional, Tuple, List



from entities import *
from physics import *
from constants import *
from ui import *


# --- Spin widget (trackpad-friendly) ---
# spin_offset is in unit-disk coordinates: (-1..1, -1..1) where +x is right english,
# and +y is DOWN on the widget (so topspin is -y).
SPIN_WIDGET_RADIUS = 60
SPIN_WIDGET_MARGIN = 20
SPIN_DOT_RADIUS = 7

def _spin_widget_center() -> Tuple[int, int]:
    return (WINDOW_SIZE[0] - SPIN_WIDGET_MARGIN - SPIN_WIDGET_RADIUS,
            WINDOW_SIZE[1] // 2)

def _spin_widget_hit(mx: int, my: int) -> bool:
    cx, cy = _spin_widget_center()
    return (mx - cx) ** 2 + (my - cy) ** 2 <= SPIN_WIDGET_RADIUS ** 2

def _spin_offset_from_mouse(mx: int, my: int) -> Tuple[float, float]:
    cx, cy = _spin_widget_center()
    dx = mx - cx
    dy = my - cy
    r = math.hypot(dx, dy)
    if r <= 1e-6:
        return (0.0, 0.0)
    max_r = SPIN_WIDGET_RADIUS - SPIN_DOT_RADIUS - 2
    if r > max_r:
        dx *= max_r / r
        dy *= max_r / r
    return (dx / max_r, dy / max_r)

def _draw_spin_widget(screen: pygame.Surface, spin_offset: Tuple[float, float], font: pygame.font.Font) -> None:
    cx, cy = _spin_widget_center()
    # outer "cue ball"
    pygame.draw.circle(screen, (235, 235, 235), (cx, cy), SPIN_WIDGET_RADIUS)
    pygame.draw.circle(screen, (25, 25, 25), (cx, cy), SPIN_WIDGET_RADIUS, 2)

    # crosshair
    pygame.draw.line(screen, (70, 70, 70), (cx - SPIN_WIDGET_RADIUS + 10, cy), (cx + SPIN_WIDGET_RADIUS - 10, cy), 1)
    pygame.draw.line(screen, (70, 70, 70), (cx, cy - SPIN_WIDGET_RADIUS + 10), (cx, cy + SPIN_WIDGET_RADIUS - 10), 1)

    # spin dot
    ox, oy = spin_offset
    max_r = SPIN_WIDGET_RADIUS - SPIN_DOT_RADIUS - 2
    dot_x = int(cx + ox * max_r)
    dot_y = int(cy + oy * max_r)
    pygame.draw.circle(screen, (220, 40, 40), (dot_x, dot_y), SPIN_DOT_RADIUS)

    # label
    label = font.render("SPIN", True, (255, 255, 255))
    rect = label.get_rect(midtop=(cx, cy + SPIN_WIDGET_RADIUS + 8))
    screen.blit(label, rect)

def _is_ball_resting(ball: "Ball") -> bool:
    v = math.hypot(ball.vx, ball.vy)
    try:
        rest_eps = float(MIN_SPEED)
    except Exception:
        rest_eps = 5.0
    if v > rest_eps:
        return False
    # If the ball has angular velocity, require that to be small too.
    for attr in ("wx", "wy", "wz"):
        if hasattr(ball, attr):
            if abs(getattr(ball, attr)) > 0.25:  # rad/s threshold
                return False
    return True

def _apply_shot_spin(ball: "Ball", vx: float, vy: float, spin_offset: Tuple[float, float]) -> None:
    """Set angular velocities from spin widget (if the Ball supports spin fields)."""
    if not (hasattr(ball, "wx") and hasattr(ball, "wy") and hasattr(ball, "wz")):
        return
    R = float(getattr(ball, "radius", BALL_RADIUS))
    speed = math.hypot(vx, vy)
    if speed < 1e-6:
        ball.wx = ball.wy = ball.wz = 0.0
        return

    # side english: +x on widget => +wz
    side = float(spin_offset[0])
    # topspin is -y because screen y points down
    top = float(-spin_offset[1])

    # base rolling spin for the given v (no-slip)
    wx_roll = -vy / R
    wy_roll =  vx / R

    # scale top/back relative to rolling spin
    TOP_BACK_FACTOR = 2.0
    factor = 1.0 + TOP_BACK_FACTOR * top
    ball.wx = wx_roll * factor
    ball.wy = wy_roll * factor

    # english magnitude proportional to speed
    SIDE_SPIN_FACTOR = 2.0
    ball.wz = SIDE_SPIN_FACTOR * side * (speed / R)



def run() -> None:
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
        # Jaws (rail segments) for all the pockets#

        # MIDDLE POCKETS
        # Top middle pocket jaws
        RailSegment(736, 157, 750, 146),  # left jaw, top
        RailSegment(864, 157, 850, 146),  # right jaw, top

        # Bottom middle pocket jaws (mirrored)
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

    # spin selection (unit-disk offset in the widget)
    spin_offset: Tuple[float, float] = (0.0, 0.0)
    spin_dragging: bool = False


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
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                # ESC cancels aiming mode
                if event.key == pygame.K_ESCAPE:
                    aiming = False
                    aim_start = None
                    aim_current = None

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                mods = pygame.key.get_mods()

                # Spin widget (click to set; drag optional). Do this first so it never triggers aiming.
                if event.button in (1, 3) and _spin_widget_hit(mx, my):
                    spin_offset = _spin_offset_from_mouse(mx, my)
                    spin_dragging = True
                    continue

                # (SHIFT + right-click) keeps your old calibration feature.
                if event.button == 3 and (mods & pygame.KMOD_SHIFT):
                    calibration_points.append((mx, my))
                    print(f"CALIBRATION CLICK at (x={mx}, y={my})")
                    continue

                # Only allow aiming/shooting when the ball is truly at rest.
                if not _is_ball_resting(cue_ball):
                    continue

                # Trackpad-friendly: aiming is a two-click toggle.
                # 1st click enters aim mode; 2nd click shoots.
                if event.button in (1, 3):
                    if not aiming:
                        aiming = True
                        aim_start = (int(cue_ball.x), int(cue_ball.y))
                        aim_current = (mx, my)
                    else:
                        # Shoot AWAY from the cursor (cursor acts like the cue butt behind the ball).
                        dx = cue_ball.x - mx
                        dy = cue_ball.y - my

                        dist = math.hypot(dx, dy)
                        if dist > 1e-6:
                            # Preserve your existing "distance * POWER_SCALE" power model
                            vx = (dx / dist) * dist * POWER_SCALE
                            vy = (dy / dist) * dist * POWER_SCALE
                            cue_ball.set_velocity(vx, vy)
                            _apply_shot_spin(cue_ball, vx, vy, spin_offset)

                        # Reset spin after each shot (optional; comment out to persist).
                        spin_offset = (0.0, 0.0)

                        aiming = False
                        aim_start = None
                        aim_current = None

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button in (1, 3):
                    spin_dragging = False

            elif event.type == pygame.MOUSEMOTION:
                if spin_dragging:
                    mx, my = event.pos
                    spin_offset = _spin_offset_from_mouse(mx, my)
                if aiming:
                    aim_current = event.pos

        # Keep aim_current in sync even if the OS/trackpad suppresses motion events
        if aiming:
            aim_current = pygame.mouse.get_pos()


        # physics update
        if (cue_ball.vx, cue_ball.vy) != (0.0, 0.0):
            update_position(cue_ball, dt)

            if is_ball_potted(cue_ball, pockets):
                reset_cue_ball(cue_ball, table)
                last_potted_time = total_time
            else:
                # First  collide with axis-aligned main rails (with opening)
                handle_wall_collision(cue_ball, table)
                # Then collide with jaws (segments)
                handle_segment_collisions(cue_ball, rail_segments)
                # Friction applying
                apply_friction(cue_ball, FRICTION_COEFF, dt, MIN_SPEED)

        # drawing
        draw_table(screen, table_image)

        # DEBUG OVERLAYS
        if DEBUG_OVERLAYS:
            draw_playfield_debug(screen, table)
            draw_pockets_debug(screen, pockets)
            draw_rail_segments_debug(screen, rail_segments)
            draw_calibration_points(screen, calibration_points)

        draw_ball(screen, cue_ball, cueball_image)

        if aiming and aim_start is not None and aim_current is not None:
            bx, by = aim_start
            ax, ay = aim_current
            # Aim line points in the actual shot direction (away from the cursor).
            mirrored = (2 * bx - ax, 2 * by - ay)
            draw_aim_line(screen, (bx, by), mirrored)

            # Simple cue stick visualization: from cursor (butt) to the ball
            pygame.draw.line(screen, (200, 170, 120), (ax, ay), (bx, by), 6)

        if last_potted_time is not None:
            if total_time - last_potted_time < POT_MESSAGE_DURATION:
                draw_potted_message(
                    screen,
                    font,
                    "Cue ball potted - reset to center",
                )
            else:
                last_potted_time = None

        # Spin selector (always on screen)
        _draw_spin_widget(screen, spin_offset, coord_font)

        # draw mouse coordinates overlay
        if SHOW_CURSOR:
            draw_mouse_coords(screen, coord_font)

        pygame.display.flip()

    pygame.quit()
    sys.exit()