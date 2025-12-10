import math
from typing import Callable, List, Optional, Tuple

from constants import (
    MIDDLE_MOUTH_LEFT_X,
    MIDDLE_MOUTH_RIGHT_X,
    RAIL_RESTITUTION,
)
from entities import Ball, Pocket, RailSegment, Table


def update_position(ball: Ball, dt: float) -> None:
    """Advance ball position by one time step.

    Parameters
    ----------
    ball : Ball
        Ball whose position will be updated in-place.
    dt : float
        Time step in seconds.
    """
    ball.x += ball.vx * dt
    ball.y += ball.vy * dt


def apply_friction(ball: Ball, mu: float, dt: float, min_speed: float) -> None:
    """Apply simple exponential damping to the ball velocity.

    When the speed drops belowal[float] = BAL the velocity is set to zero to
    avoid infinitely long sliding with tiny speeds.

    Parameters
    ----------
    ball : Ball
        Ball whose velocity will be updated in-place.
    mu : float
        Dimensionless friction coefficient.
    dt : float
        Time step in seconds.
    min_speed : float
        Velocity threshold (in pixels per second) below which the ball is
        considered stopped.
    """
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
    """Handle collisions of the ball with the main rectangular rails.

    The rails follow the inner table rectangle, but the top and bottom
    rails are opened in an interval around the middle pockets defined by
    `MIDDLE_MOUTH_LEFT_X` and `MIDDLE_MOUTH_RIGHT_X`.
    """
    in_middle_open_x = MIDDLE_MOUTH_LEFT_X <= ball.x <= MIDDLE_MOUTH_RIGHT_X

    # Left / right rails:
    if ball.x - ball.radius < table.left and 218 < ball.y < 778:
        ball.x = table.left + ball.radius
        ball.vx = -ball.vx * RAIL_RESTITUTION
    elif ball.x + ball.radius > table.right and 218 < ball.y < 778:
        ball.x = table.right - ball.radius
        ball.vx = -ball.vx * RAIL_RESTITUTION

    # Top rail: disabled above the middle pocket opening
    if (
        ball.y - ball.radius < table.top
        and not in_middle_open_x
        and 240 < ball.x < 1365
    ):
        ball.y = table.top + ball.radius
        ball.vy = -ball.vy * RAIL_RESTITUTION

    # Bottom rail: disabled below the middle pocket opening
    elif (
        ball.y + ball.radius > table.bottom
        and not in_middle_open_x
        and 240 < ball.x < 1365
    ):
        ball.y = table.bottom - ball.radius
        ball.vy = -ball.vy * RAIL_RESTITUTION


def handle_segment_collisions(ball: Ball, segments: List[RailSegment]) -> None:
    """Collide a circular ball with a list of straight line segments.

    For each segmentл, лузы, борта)
│   ├── physicwe compute the closest point
    to the ball centre, check for overlap, push the ball out along the normal
    and reflect + damp the velocity (same restitution as for the main rails).

    Parameters
    ----------
    ball : Ball
        Ball whose position and velocity may be corrected.
    segments : list[RailSegment]
        List of custom rail segments (jaws for all the pockets).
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
        if ab_len_sq == 0.0:
            continue

        t = (apx * abx + apy * aby) / ab_len_sq
        if t < 0.0:
            t = 0.0
        elif t > 1.0:
            t = 1.0

        closest_x = ax + t * abx
        closest_y = ay + t * aby

        dx = px - closest_x
        dy = py - closest_y
        dist = math.hypot(dx, dy)

        if dist == 0.0:
            continue

        overlap = ball.radius - dist
        if overlap > 0.0:
            nx = dx / dist
            ny = dy / dist

            ball.x += nx * overlap
            ball.y += ny * overlap

            vn = ball.vx * nx + ball.vy * ny
            vt_x = ball.vx - vn * nx
            vt_y = ball.vy - vn * ny

            vn_after = -RAIL_RESTITUTION * vn
            ball.vx = vt_x + vn_after * nx
            ball.vy = vt_y + vn_after * ny


def handle_ball_collisions(balls: List[Ball], on_collision: Optional[Callable[[Ball, Ball], None]] = None,) -> None:
    """Resolve elastic collisions between equal-mass balls.

    Parameters
    ----------
    balls:
        List of active balls (not pocketed) on the table.
    on_collision:
        Optional callback that is called once per colliding pair
        with the two Ball objects. Used by the rules engine to
        detect which ball was hit first by the cue.
    """
    n = len(balls)
    if n <= 1:
        return

    for i in range(n):
        bi = balls[i]
        for j in range(i + 1, n):
            bj = balls[j]

            dx = bj.x - bi.x
            dy = bj.y - bi.y
            dist2 = dx * dx + dy * dy
            min_dist = bi.radius + bj.radius

            if dist2 == 0.0 or dist2 >= min_dist * min_dist:
                continue

            dist = math.sqrt(dist2)
            if dist == 0.0:
                # Arbitrary separation direction if they fully overlap
                nx = 1.0
                ny = 0.0
            else:
                nx = dx / dist
                ny = dy / dist

            # Separate balls so they are no longer overlapping
            overlap = min_dist - dist
            bi.x -= 0.5 * overlap * nx
            bi.y -= 0.5 * overlap * ny
            bj.x += 0.5 * overlap * nx
            bj.y += 0.5 * overlap * ny

            # Relative velocity along the normal
            dvx = bj.vx - bi.vx
            dvy = bj.vy - bi.vy
            rel_norm = dvx * nx + dvy * ny

            if rel_norm > 0.0:
                # Balls are moving apart; no impulse
                continue

            # For equal masses: exchange the normal components
            impulse = -rel_norm
            ivx = impulse * nx
            ivy = impulse * ny

            bi.vx -= ivx
            bi.vy -= ivy
            bj.vx += ivx
            bj.vy += ivy

            if on_collision is not None:
                on_collision(bi, bj)


def compute_shot_velocity(
    cue_ball_pos: Tuple[float, float],
    aim_pos: Tuple[float, float],
    power_scale: float,
) -> Tuple[float, float]:
    """Compute initial cue ball velocity from mouse positions and shot power.

    Parameters
    ----------
    cue_ball_pos : (float, float)
        Current centre of the cue ball in pixels.
    aim_pos : (float, float)
        Mouse position where the player releases the shot.
    power_scale : float
        Dimensionless shot strength multiplier.

    Returns
    -------
    (vx, vy) : tuple[float, float]
        Initial velocity components in pixels per second.
    """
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
    """Create 6 pockets: 4 corners + 2 in the middle of the long rails."""
    mid_x = table.center_x
    return [
        # corner pockets
        Pocket(table.left, table.top, radius),
        Pocket(table.right, table.top, radius),
        Pocket(table.left, table.bottom, radius),
        Pocket(table.right, table.bottom, radius),
        # middle pockets (centres are slightly above/below the rails)
        Pocket(mid_x, table.top - 20, radius),
        Pocket(mid_x, table.bottom + 20, radius),
    ]


def is_ball_potted(ball: Ball, pockets: List[Pocket]) -> bool:
    """Return True if the ball centre lies inside any pocket radius."""
    for pocket in pockets:
        if math.hypot(ball.x - pocket.x, ball.y - pocket.y) <= pocket.radius:
            return True
    return False


def reset_cue_ball(ball: Ball, table: Table) -> None:
    """Reset the cue ball to the table centre with zero velocity."""
    ball.x = table.center_x
    ball.y = table.center_y
    ball.vx = 0.0
    ball.vy = 0.0
