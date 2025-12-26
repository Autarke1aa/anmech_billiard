import math
from typing import Callable, List, Optional, Tuple

from constants import (
    BALL_MASS,
    G_PIX,
    MIDDLE_MOUTH_LEFT_X,
    MIDDLE_MOUTH_RIGHT_X,
    MU_K_SLIDE,
    MU_RAIL,
    MU_R_ROLL,
    RAIL_RESTITUTION,
    REST_EPS_V,
    REST_EPS_W,
    SLIP_EPS,
    SPIN_GAIN_INPLANE,
    SPIN_GAIN_Z,
    SPIN_Z_DAMP,
)
from entities import Ball, Pocket, RailSegment, Table


def _inertia(m: float, r: float) -> float:
    """Moment of inertia of a uniform solid sphere: I = 2/5 m R^2."""
    return (2.0 / 5.0) * m * r * r


def update_position(ball: Ball, dt: float) -> None:
    ball.x += ball.vx * dt
    ball.y += ball.vy * dt


def _slip_velocity(ball: Ball) -> Tuple[float, float]:
    """v_slip = (v_x - R w_y, v_y + R w_x) (see pasted.txt)."""
    r = float(ball.radius)
    return (ball.vx - r * ball.wy, ball.vy + r * ball.wx)


def _advance_spin_marker(ball: Ball, dt: float) -> None:
    """Integrate a marker point on the ball surface for visual spin."""
    # m' = ω × m
    wx, wy, wz = ball.wx, ball.wy, ball.wz
    mx, my, mz = ball.mx, ball.my, ball.mz

    dmx = wy * mz - wz * my
    dmy = wz * mx - wx * mz
    dmz = wx * my - wy * mx

    mx += dmx * dt
    my += dmy * dt
    mz += dmz * dt

    # Renormalize
    norm = math.sqrt(mx * mx + my * my + mz * mz)
    if norm > 0.0:
        mx /= norm
        my /= norm
        mz /= norm

    ball.mx, ball.my, ball.mz = mx, my, mz


def apply_table_dynamics(ball: Ball, dt: float) -> None:
    """Advance v and ω by one step using the document's friction model.

    Sliding (Coulomb) friction acts opposite the slip velocity at the cloth
    contact point:
        F_fr = -mu_k m g * v_slip/|v_slip|,  v_slip != 0.
    The coupled Newton–Euler system implies (for a solid sphere) that
    |v_slip| decays linearly at rate (7/2) mu_k g until it reaches 0.

    Once v_slip ~ 0, we switch to a rolling-resistance model (mu_r) and enforce
    the pure-rolling kinematic constraint.
    """
    m = BALL_MASS
    r = float(ball.radius)
    I = _inertia(m, r)

    # 1) Sliding phase: impulse-based update that enforces finite-time slip decay.
    sx, sy = _slip_velocity(ball)
    s_mag = math.hypot(sx, sy)

    if s_mag > SLIP_EPS:
        # Coulomb friction impulse limit over dt
        J_lim = MU_K_SLIDE * m * G_PIX * dt

        # Impulse required to eliminate slip exactly in this time step:
        # Δv_slip = (7/(2m)) J  ->  J_req = -(2m/7) v_slip
        J_req_x = -(2.0 * m / 7.0) * sx
        J_req_y = -(2.0 * m / 7.0) * sy
        J_req_mag = math.hypot(J_req_x, J_req_y)

        if J_req_mag <= J_lim:
            Jx, Jy = J_req_x, J_req_y
        else:
            # Full Coulomb impulse opposite slip
            hx, hy = sx / s_mag, sy / s_mag
            Jx, Jy = -J_lim * hx, -J_lim * hy

        # Linear velocity update: Δv = J/m
        ball.vx += Jx / m
        ball.vy += Jy / m

        # Angular velocity update from torque: r = -R zhat
        # Δω = (r × J) / I -> (R/I)*(Jy, -Jx, 0)
        ball.wx += (r / I) * Jy
        ball.wy += (r / I) * (-Jx)

    # Recompute slip after the sliding update
    sx, sy = _slip_velocity(ball)
    s_mag = math.hypot(sx, sy)

    # 2) Rolling phase: apply rolling resistance and enforce pure rolling.
    if s_mag <= SLIP_EPS:
        v_mag = math.hypot(ball.vx, ball.vy)
        if v_mag > 0.0:
            dv = MU_R_ROLL * G_PIX * dt
            new_v = max(0.0, v_mag - dv)
            if new_v == 0.0:
                ball.vx = 0.0
                ball.vy = 0.0
            else:
                scale = new_v / v_mag
                ball.vx *= scale
                ball.vy *= scale

        # Pure rolling constraint (from pasted.txt):
        # v_x = R ω_y,  v_y = -R ω_x  -> ω_x = -v_y/R, ω_y = v_x/R
        ball.wx = -ball.vy / r
        ball.wy = ball.vx / r

    # 3) Damping of vertical spin (english)
    if ball.wz != 0.0:
        ball.wz *= math.exp(-SPIN_Z_DAMP * dt)

    # 4) Stop thresholds
    if (
        math.hypot(ball.vx, ball.vy) < REST_EPS_V
        and math.hypot(sx, sy) < SLIP_EPS
        and math.sqrt(ball.wx * ball.wx + ball.wy * ball.wy + ball.wz * ball.wz)
        < REST_EPS_W
    ):
        ball.vx = ball.vy = 0.0
        ball.wx = ball.wy = ball.wz = 0.0

    _advance_spin_marker(ball, dt)


def apply_cue_strike(
    ball: Ball,
    aim_pos: Tuple[float, float],
    power_scale: float,
    spin_offset: Tuple[float, float],
) -> float:
    """Set initial (v, ω) from a cue strike.

    We treat the strike as an impulse J applied along the shot direction.
    The user-selected spin offset is interpreted as where the cue hits the
    *face* of the cue ball:
      - spin_offset.x: left/right offset (side spin -> ω_z)
      - spin_offset.y: up/down offset (top/back -> ω in-plane)

    Returns
    -------
    float
        Normalized power factor in [0,1] (useful for audio).
    """
    cx, cy = ball.x, ball.y
    ax, ay = aim_pos

    # Shot direction is from the ball toward the aim point (intuitive aiming).
    dx = ax - cx
    dy = ay - cy
    dist = math.hypot(dx, dy)
    if dist <= 1e-6:
        return 0.0

    ux, uy = dx / dist, dy / dist

    # Speed is proportional to distance to the aim point.
    # (The game layer clamps dist for UI; here we just scale.)
    speed = dist * power_scale

    m = BALL_MASS
    r = float(ball.radius)
    I = _inertia(m, r)
    J = m * speed

    # Linear impulse: m Δv = J d
    ball.vx = speed * ux
    ball.vy = speed * uy

    # Map spin widget to an offset on the ball face.
    # Convention: dragging the dot UP on screen corresponds to topspin,
    # i.e. a positive "height" (h > 0).
    sxo, syo = spin_offset
    side = max(-1.0, min(1.0, sxo))
    up = max(-1.0, min(1.0, -syo))

    # p is the in-plane unit vector perpendicular to the shot direction.
    px, py = -uy, ux

    # In-plane spin from vertical offset (top/back) (see pasted.txt impulse model)
    h = 0.90 * r * up
    ball.wx = SPIN_GAIN_INPLANE * (h * J / I) * px
    ball.wy = SPIN_GAIN_INPLANE * (h * J / I) * py

    # Vertical spin from side offset (english)
    ball.wz = SPIN_GAIN_Z * (-(0.90 * r * side * J) / I)

    # Reset visual marker to a slightly off-centre point so spin is visible
    ball.mx, ball.my, ball.mz = 0.55, 0.0, 0.835

    # Power factor for audio
    return min(dist / 300.0, 1.0)


def handle_wall_collision(ball: Ball, table: Table) -> bool:
    """Axis-aligned rectangle rails, with an opening near the middle pockets.

    Returns True if a collision occurred.
    """
    collided = False
    in_middle_open_x = MIDDLE_MOUTH_LEFT_X <= ball.x <= MIDDLE_MOUTH_RIGHT_X

    # Left / right rails (clamped by y-range to avoid pocket regions)
    if ball.x - ball.radius < table.left and 218 < ball.y < 778:
        ball.x = table.left + ball.radius
        _resolve_cushion(ball, n=(1.0, 0.0), restitution=RAIL_RESTITUTION)
        collided = True
    elif ball.x + ball.radius > table.right and 218 < ball.y < 778:
        ball.x = table.right - ball.radius
        _resolve_cushion(ball, n=(-1.0, 0.0), restitution=RAIL_RESTITUTION)
        collided = True

    # Top rail (disabled above the middle opening)
    if (
        ball.y - ball.radius < table.top
        and not in_middle_open_x
        and 240 < ball.x < 1365
    ):
        ball.y = table.top + ball.radius
        _resolve_cushion(ball, n=(0.0, 1.0), restitution=RAIL_RESTITUTION)
        collided = True
    # Bottom rail
    elif (
        ball.y + ball.radius > table.bottom
        and not in_middle_open_x
        and 240 < ball.x < 1365
    ):
        ball.y = table.bottom - ball.radius
        _resolve_cushion(ball, n=(0.0, -1.0), restitution=RAIL_RESTITUTION)
        collided = True

    return collided


def handle_segment_collisions(ball: Ball, segments: List[RailSegment]) -> bool:
    """Collide a circular ball with straight jaw segments.

    Returns True if any collision occurred.
    """
    collided = False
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
        t = max(0.0, min(1.0, t))

        cx = ax + t * abx
        cy = ay + t * aby

        dx = px - cx
        dy = py - cy
        dist_sq = dx * dx + dy * dy
        r = float(ball.radius)
        if dist_sq >= r * r or dist_sq == 0.0:
            continue

        dist = math.sqrt(dist_sq)
        nx = dx / dist
        ny = dy / dist

        # Push out of the segment
        overlap = r - dist
        ball.x += nx * overlap
        ball.y += ny * overlap

        _resolve_cushion(ball, n=(nx, ny), restitution=RAIL_RESTITUTION)
        collided = True

    return collided


def _resolve_cushion(ball: Ball, n: Tuple[float, float], restitution: float) -> None:
    """Impulse-based ball–cushion response with friction and side spin.

    Mirrors the structure in pasted.txt (section 4.2): normal restitution
    plus a Coulomb-limited tangential impulse that couples to ω_z.
    """
    nx, ny = n
    n_mag = math.hypot(nx, ny)
    if n_mag <= 1e-9:
        return
    nx, ny = nx / n_mag, ny / n_mag

    # Tangent (90° rotation)
    tx, ty = -ny, nx

    # Normal velocity (into cushion is negative if n points outwards)
    v_n = ball.vx * nx + ball.vy * ny
    if v_n >= 0.0:
        return

    m = BALL_MASS
    r = float(ball.radius)
    I = _inertia(m, r)

    # 1) Normal impulse sets v_n^+ = -e v_n^-
    Jn = -(1.0 + restitution) * m * v_n

    ball.vx += (Jn / m) * nx
    ball.vy += (Jn / m) * ny

    # 2) Tangential impulse tries to reduce slip at the cushion contact point.
    # Contact point relative vector r_c = -R n.
    # In 2D top-down, ω_z contributes tangential surface velocity of ±ω_z R.
    v_t = ball.vx * tx + ball.vy * ty
    u_t = v_t - ball.wz * r

    # Effective mass for tangential impulse for a solid sphere at a point:
    # m_eff = 1 / (1/m + R^2/I) = 2m/7
    m_eff = 1.0 / (1.0 / m + (r * r) / I)
    Jt_star = -m_eff * u_t
    Jt_max = MU_RAIL * abs(Jn)
    Jt = max(-Jt_max, min(Jt_star, Jt_max))

    ball.vx += (Jt / m) * tx
    ball.vy += (Jt / m) * ty

    # Spin change from torque: Δω_z = -(R/I) Jt
    ball.wz += -(r / I) * Jt


def handle_ball_collisions(
    balls: List[Ball],
    on_collision: Optional[Callable[[Ball, Ball], None]] = None,
) -> None:
    """Simple equal-mass elastic ball–ball collisions (no spin transfer).

    Not used in the single-ball prototype, but kept for forward compatibility.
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
            nx = dx / dist
            ny = dy / dist

            overlap = min_dist - dist
            bi.x -= 0.5 * overlap * nx
            bi.y -= 0.5 * overlap * ny
            bj.x += 0.5 * overlap * nx
            bj.y += 0.5 * overlap * ny

            dvx = bj.vx - bi.vx
            dvy = bj.vy - bi.vy
            rel_norm = dvx * nx + dvy * ny
            if rel_norm > 0.0:
                continue

            impulse = -rel_norm
            ivx = impulse * nx
            ivy = impulse * ny
            bi.vx -= ivx
            bi.vy -= ivy
            bj.vx += ivx
            bj.vy += ivy

            if on_collision is not None:
                on_collision(bi, bj)


def create_standard_pockets(table: Table, radius: float) -> List[Pocket]:
    mid_x = table.center_x
    return [
        Pocket(table.left, table.top, radius),
        Pocket(table.right, table.top, radius),
        Pocket(table.left, table.bottom, radius),
        Pocket(table.right, table.bottom, radius),
        Pocket(mid_x, table.top - 20, radius),
        Pocket(mid_x, table.bottom + 20, radius),
    ]


def is_ball_potted(ball: Ball, pockets: List[Pocket]) -> bool:
    for pocket in pockets:
        if math.hypot(ball.x - pocket.x, ball.y - pocket.y) <= pocket.radius:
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
    ball.mx, ball.my, ball.mz = 0.55, 0.0, 0.835
