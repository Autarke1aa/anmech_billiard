import math
from typing import List, Tuple



from constants import *
from entities import *



def update_position(ball: Ball, dt: float) -> None:
    ball.x += ball.vx * dt
    ball.y += ball.vy * dt


def apply_friction(ball: Ball, mu: float, dt: float, min_speed: float) -> None:
    speed = math.hypot(ball.vx, ball.vy)
    if speed < min_speed:
        ball.vx = 0.0
        ball.vy = 0.0
        return

    factor = math.exp(-mu * dt)
    ball.vx *= factor
    ball.vy *= factor

    if math.hypot(ball.vx, ball.vy) < min_speed:
        ball.vx = 0.0
        ball.vy = 0.0


def handle_wall_collision(ball: Ball, table: Table) -> None:
    """
    Axis-aligned rails for the main rectangle, but with an opening around the
    middle pockets on the top and bottom rails.
    """
    in_middle_open_x = (
        MIDDLE_MOUTH_LEFT_X <= ball.x <= MIDDLE_MOUTH_RIGHT_X
    )

    # Left / right rails: always active
    if ball.x - ball.radius < table.left and ball.y > 218 and ball.y < 778: # CAUTION the additional conditions could change depending on the table size
        ball.x = table.left + ball.radius
        ball.vx = -ball.vx * RAIL_RESTITUTION
    elif ball.x + ball.radius > table.right and ball.y > 218 and ball.y < 778:
        ball.x = table.right - ball.radius
        ball.vx = -ball.vx * RAIL_RESTITUTION

    # Top rail: disabled above the middle pocket opening
    if ball.y - ball.radius < table.top and not in_middle_open_x and ball.x > 240 and ball.x < 1365:
        ball.y = table.top + ball.radius
        ball.vy = -ball.vy * RAIL_RESTITUTION

    # Bottom rail: disabled below the middle pocket opening
    elif ball.y + ball.radius > table.bottom and not in_middle_open_x and ball.x > 240 and ball.x < 1365:
        ball.y = table.bottom - ball.radius
        ball.vy = -ball.vy * RAIL_RESTITUTION


def handle_segment_collisions(ball: Ball, segments: List[RailSegment]) -> None:
    """
    Collide a circular ball with a list of straight line segments.

    Each segment is [A(x1, y1) -> B(x2, y2)].
    We find the closest point on the segment to the ball center,
    check overlap, push the ball out along the normal,
    and reflect + damp the velocity (same as rails).
    """
    for seg in segments:
        ax, ay = seg.x1, seg.y1
        bx, by = seg.x2, seg.y2
        px, py = ball.x, ball.y

        abx = bx - ax
        aby = by - ay
        apx = px - ax
        apy = py - ay

        ab_len_sq = abx * abx + aby * aby
        if ab_len_sq == 0:
            # Degenerate segment, skip
            continue

        # Project AP onto AB, clamp to [0, 1] to stay on the segment
        t = (apx * abx + apy * aby) / ab_len_sq
        t = max(0.0, min(1.0, t))

        # Closest point C on segment to ball center P
        cx = ax + t * abx
        cy = ay + t * aby

        dx = px - cx
        dy = py - cy
        dist = math.hypot(dx, dy)

        if dist == 0.0:
            # Center exactly on the segment -> choose a normal
            seg_len = math.sqrt(ab_len_sq)
            if seg_len == 0:
                continue
            nx = -aby / seg_len
            ny = abx / seg_len
            dist = 1.0
        else:
            nx = dx / dist
            ny = dy / dist

        overlap = ball.radius - dist
        if overlap > 0:
            # Push ball out of the segment
            ball.x += nx * overlap
            ball.y += ny * overlap

            # Reflect velocity with damping in the normal direction
            vn = ball.vx * nx + ball.vy * ny
            vt_x = ball.vx - vn * nx
            vt_y = ball.vy - vn * ny

            vn_after = -RAIL_RESTITUTION * vn
            ball.vx = vt_x + vn_after * nx
            ball.vy = vt_y + vn_after * ny


def compute_shot_velocity(
    cue_ball_pos: Tuple[float, float],
    aim_pos: Tuple[float, float],
    power_scale: float,
) -> Tuple[float, float]:
    cx, cy = cue_ball_pos
    ax, ay = aim_pos
    dx = ax - cx
    dy = ay - cy

    dist = math.hypot(dx, dy)
    if dist == 0.0:
        return 0.0, 0.0

    vx = (dx / dist) * dist * power_scale
    vy = (dy / dist) * dist * power_scale
    return vx, vy


def create_standard_pockets(table: Table, radius: float) -> List[Pocket]:
    """6 pockets: 4 corners + 2 at middle of long rails."""
    mid_x = table.center_x
    return [
        # corner pockets
        Pocket(table.left, table.top, radius),
        Pocket(table.right, table.top, radius),
        Pocket(table.left, table.bottom, radius),
        Pocket(table.right, table.bottom, radius),
        # middle pockets (centers are slightly above/below rails)
        Pocket(mid_x, table.top - 20, radius),
        Pocket(mid_x, table.bottom + 20, radius),
    ]


def is_ball_potted(ball: Ball, pockets: List[Pocket]) -> bool:
    """Pot when center of ball is inside the pocket circle."""
    for p in pockets:
        if math.hypot(ball.x - p.x, ball.y - p.y) <= p.radius:
            return True
    return False


def reset_cue_ball(ball: Ball, table: Table) -> None:
    ball.x = table.center_x
    ball.y = table.center_y
    ball.vx = 0.0
    ball.vy = 0.0