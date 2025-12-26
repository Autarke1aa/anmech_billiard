import math
from typing import List, Tuple

from constants import (
    BALL_MASS,
    GRAVITY,
    MAX_PULLBACK_PX,
    MIDDLE_MOUTH_LEFT_X,
    MIDDLE_MOUTH_RIGHT_X,
    MU_RAIL,
    MU_ROLL,
    MU_SLIDE,
    RAIL_RESTITUTION,
    SIDE_SPIN_FACTOR,
    SPIN_Z_DAMP,
    TOP_BACK_FACTOR,
)
from entities import Ball, Pocket, RailSegment, Table


def update_position(ball: Ball, dt: float) -> None:
    """Integrate position and update the visible spin marker."""
    ball.x += ball.vx * dt
    ball.y += ball.vy * dt
    _update_marker(ball, dt)


def apply_friction(ball: Ball, mu: float, dt: float, min_speed: float) -> None:
    """Table contact model (sliding -> rolling) plus rolling resistance.

    The signature matches your previous call-site; `mu` is intentionally ignored
    because the realistic model is controlled via MU_SLIDE/MU_ROLL in constants.
    """
    _apply_table_contact(ball, dt)
    _maybe_sleep(ball, min_speed)


def handle_wall_collision(ball: Ball, table: Table) -> None:
    """Axis-aligned rails for the main rectangle, with the middle-pocket openings."""
    in_middle_open_x = MIDDLE_MOUTH_LEFT_X <= ball.x <= MIDDLE_MOUTH_RIGHT_X

    # Left / right rails:
    if ball.x - ball.radius < table.left and 218 < ball.y < 778:
        ball.x = table.left + ball.radius
        _resolve_rail_collision(ball, nx=1.0, ny=0.0)
    elif ball.x + ball.radius > table.right and 218 < ball.y < 778:
        ball.x = table.right - ball.radius
        _resolve_rail_collision(ball, nx=-1.0, ny=0.0)

    # Top rail: disabled above the middle pocket opening
    if (
        ball.y - ball.radius < table.top
        and not in_middle_open_x
        and 240 < ball.x < 1365
    ):
        ball.y = table.top + ball.radius
        _resolve_rail_collision(ball, nx=0.0, ny=1.0)

    # Bottom rail: disabled below the middle pocket opening
    elif (
        ball.y + ball.radius > table.bottom
        and not in_middle_open_x
        and 240 < ball.x < 1365
    ):
        ball.y = table.bottom - ball.radius
        _resolve_rail_collision(ball, nx=0.0, ny=-1.0)


def handle_segment_collisions(ball: Ball, segments: List[RailSegment]) -> None:
    """Collide a circular ball with straight rail segments (pocket jaws)."""
    for seg in segments:
        ax, ay, bx, by = seg.x1, seg.y1, seg.x2, seg.y2
        abx = bx - ax
        aby = by - ay
        apx = ball.x - ax
        apy = ball.y - ay

        ab_len2 = abx * abx + aby * aby
        if ab_len2 <= 1e-12:
            continue

        t = max(0.0, min(1.0, (apx * abx + apy * aby) / ab_len2))
        cx = ax + t * abx
        cy = ay + t * aby

        dx = ball.x - cx
        dy = ball.y - cy
        dist = math.hypot(dx, dy)
        if dist <= 1e-9:
            # rare: exactly on the line; pick a stable normal
            nx, ny = 0.0, -1.0
            dist = 1e-9
        else:
            nx, ny = dx / dist, dy / dist

        overlap = ball.radius - dist
        if overlap > 0.0:
            # Push out of the segment
            ball.x += nx * overlap
            ball.y += ny * overlap

            # Only resolve if we are moving into the segment
            vn = ball.vx * nx + ball.vy * ny
            if vn < 0.0:
                _resolve_rail_collision(ball, nx=nx, ny=ny)


def compute_shot_velocity(
    cue_ball_pos: Tuple[float, float],
    aim_pos: Tuple[float, float],
    power_scale: float,
) -> Tuple[float, float]:
    """Cue-like aiming: the mouse represents the cue butt; the ball moves away from the mouse."""
    cx, cy = cue_ball_pos
    mx, my = aim_pos

    dx = cx - mx
    dy = cy - my
    dist = math.hypot(dx, dy)
    if dist <= 1e-9:
        return 0.0, 0.0

    pull = min(dist, float(MAX_PULLBACK_PX))
    speed = pull * power_scale

    ux = dx / dist
    uy = dy / dist
    return ux * speed, uy * speed


def apply_cue_spin_from_widget(
    ball: Ball,
    spin_offset: Tuple[float, float],
    shot_velocity: Tuple[float, float],
) -> None:
    """Convert (sx, sy) from the spin widget to angular velocity (wx, wy, wz)."""
    sx, sy = spin_offset
    vx, vy = shot_velocity
    speed = math.hypot(vx, vy)
    if speed <= 1e-9:
        ball.set_spin(0.0, 0.0, 0.0)
        return

    r = float(ball.radius)

    # Baseline: pure rolling without slip
    wx_roll = -vy / r
    wy_roll = vx / r

    roll_mult = 1.0 + TOP_BACK_FACTOR * sy
    roll_mult = max(-2.5, min(3.5, roll_mult))

    # Top/back: scale the rolling component.
    wx = wx_roll * roll_mult
    wy = wy_roll * roll_mult

    # Side spin (English). Negative sign chosen so "left" on the widget produces left deflection off rails.
    wz = -SIDE_SPIN_FACTOR * sx * speed / r

    ball.set_spin(wx, wy, wz)


def create_standard_pockets(table: Table, radius: float) -> List[Pocket]:
    """6 pockets: 4 corners + 2 at middle of long rails."""
    mid_x = table.center_x
    return [
        # corner pockets
        Pocket(table.left, table.top, radius),
        Pocket(table.right, table.top, radius),
        Pocket(table.left, table.bottom, radius),
        Pocket(table.right, table.bottom, radius),
        # middle pockets
        Pocket(mid_x, table.top, radius),
        Pocket(mid_x, table.bottom, radius),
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
    ball.wx = 0.0
    ball.wy = 0.0
    ball.wz = 0.0
    ball.marker_x = 0.0
    ball.marker_y = -0.55
    ball.marker_z = 0.835


# -----------------------
# Internal helpers
# -----------------------

def _update_marker(ball: Ball, dt: float) -> None:
    """Integrate a single surface marker: d m / dt = ω × m."""
    wx, wy, wz = ball.wx, ball.wy, ball.wz
    mx, my, mz = ball.marker_x, ball.marker_y, ball.marker_z

    dmx = wy * mz - wz * my
    dmy = wz * mx - wx * mz
    dmz = wx * my - wy * mx

    mx += dmx * dt
    my += dmy * dt
    mz += dmz * dt

    norm = math.sqrt(mx * mx + my * my + mz * mz)
    if norm > 1e-12:
        mx /= norm
        my /= norm
        mz /= norm

    ball.marker_x, ball.marker_y, ball.marker_z = mx, my, mz


def _apply_table_contact(ball: Ball, dt: float) -> None:
    """Apply slip friction and rolling resistance, updating both v and (wx, wy)."""
    m = float(BALL_MASS)
    r = float(ball.radius)
    I = (2.0 / 5.0) * m * r * r

    # Surface velocity of the bottom contact point relative to the cloth.
    # v_contact = v + ω × (-R k) = (vx - wy R, vy + wx R)
    slip_x = ball.vx - ball.wy * r
    slip_y = ball.vy + ball.wx * r
    slip_speed = math.hypot(slip_x, slip_y)

    if slip_speed > 1e-9:
        # Coulomb friction limited by μ N: => acceleration magnitude = μ g
        a = MU_SLIDE * GRAVITY
        dv = min(a * dt, slip_speed)

        ux = slip_x / slip_speed
        uy = slip_y / slip_speed

        dvx = -dv * ux
        dvy = -dv * uy

        ball.vx += dvx
        ball.vy += dvy

        # Impulse J = m Δv
        Jx = m * dvx
        Jy = m * dvy

        # Torque impulse from r = (0, 0, -R): Δωx = -R*Jy/I, Δωy = R*Jx/I
        ball.wx += (-r * Jy) / I
        ball.wy += (r * Jx) / I

    # Rolling resistance (slow bleed even with pure rolling).
    v_speed = math.hypot(ball.vx, ball.vy)
    if v_speed > 1e-9:
        a_roll = MU_ROLL * GRAVITY
        dv = min(a_roll * dt, v_speed)
        ball.vx -= dv * (ball.vx / v_speed)
        ball.vy -= dv * (ball.vy / v_speed)

    # Side spin decays on cloth.
    ball.wz *= math.exp(-SPIN_Z_DAMP * dt)


def _maybe_sleep(ball: Ball, min_speed: float) -> None:
    """Stop tiny residual motion, without killing draw/reverse immediately."""
    v = math.hypot(ball.vx, ball.vy)
    r = float(ball.radius)
    slip = math.hypot(ball.vx - ball.wy * r, ball.vy + ball.wx * r)

    w_xy = math.hypot(ball.wx, ball.wy)
    w_z = abs(ball.wz)

    if v < min_speed and slip < min_speed and w_xy < 0.6 and w_z < 0.6:
        ball.vx = 0.0
        ball.vy = 0.0
        ball.wx = 0.0
        ball.wy = 0.0
        ball.wz = 0.0


def _resolve_rail_collision(ball: Ball, nx: float, ny: float) -> None:
    """Resolve cushion collision with normal restitution + tangential friction (English)."""
    # Normal/tangent basis
    tx, ty = -ny, nx

    # Decompose
    vn = ball.vx * nx + ball.vy * ny
    vt = ball.vx * tx + ball.vy * ty

    # Reflect the normal component
    vn_after = -RAIL_RESTITUTION * vn
    ball.vx += (vn_after - vn) * nx
    ball.vy += (vn_after - vn) * ny

    # Tangential friction with spin coupling (2D English model).
    m = float(BALL_MASS)
    r = float(ball.radius)
    I = (2.0 / 5.0) * m * r * r

    # Relative tangential speed at the contact: vt - R*wz
    v_rel_t = vt - r * ball.wz

    # Effective mass for tangential impulse (translation + rotation):
    # 1/m_eff = 1/m + R^2/I => m_eff = 2/7 m for a solid sphere
    m_eff = 1.0 / (1.0 / m + (r * r) / I)

    # Normal impulse magnitude (for Coulomb limit)
    Jn = m * (vn_after - vn)
    Jn_mag = abs(Jn)

    Jt_des = -m_eff * v_rel_t
    Jt_max = MU_RAIL * Jn_mag
    if Jt_des > Jt_max:
        Jt = Jt_max
    elif Jt_des < -Jt_max:
        Jt = -Jt_max
    else:
        Jt = Jt_des

    # Apply tangential impulse to translation
    ball.vx += (Jt / m) * tx
    ball.vy += (Jt / m) * ty

    # Apply to side spin (Δwz = (-R*Jt)/I)
    ball.wz += (-r * Jt) / I
