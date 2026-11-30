import math
from typing import List, Tuple

from constants import (
    BALL_RADIUS,
    BALL_RESTITUTION,
    GRAVITY,
    MIN_SPEED,
    MIN_SPIN,
    MIN_SLIP,
    MU_K_SLIDE,
    MU_R_ROLL,
    MU_RAIL,
    RAIL_RESTITUTION,
    MIDDLE_MOUTH_LEFT_X,
    MIDDLE_MOUTH_RIGHT_X,
)
from entities import Ball, Pocket, RailSegment, Table


# ----------------------- Core kinematics -----------------------

def update_position(ball: Ball, dt: float) -> None:
    """Advance position using current linear velocity."""
    ball.x += ball.vx * dt
    ball.y += ball.vy * dt


def _update_marker(ball: Ball, dt: float) -> None:
    """Rotate a unit marker vector using d m / dt = ω × m."""
    mx, my, mz = ball.marker_x, ball.marker_y, ball.marker_z
    wx, wy, wz = ball.wx, ball.wy, ball.wz

    # ω × m
    dmx = wy * mz - wz * my
    dmy = wz * mx - wx * mz
    dmz = wx * my - wy * mx

    mx += dmx * dt
    my += dmy * dt
    mz += dmz * dt

    # renormalize gently
    n = math.sqrt(mx * mx + my * my + mz * mz)
    if n > 0:
        mx /= n
        my /= n
        mz /= n

    ball.marker_x, ball.marker_y, ball.marker_z = mx, my, mz


# ----------------------- Cloth dynamics (document-based) -----------------------

def _v_slip(ball: Ball) -> Tuple[float, float]:
    """Slip velocity at the cloth contact point (xy-plane)."""
    R = float(ball.radius)
    # v_slip = (v_x - R*ω_y, v_y + R*ω_x)
    return (ball.vx - R * ball.wy, ball.vy + R * ball.wx)


def apply_friction(ball: Ball, mu_unused: float, dt: float, min_speed: float) -> None:
    """Apply cloth interaction: sliding → rolling transition + rolling resistance.

    Signature kept for compatibility with existing game loop, but parameters
    mu_unused/min_speed are ignored in favour of constants matching the
    document-based model.
    """
    if dt <= 0.0:
        return

    m = 1.0  # mass cancels out in the slip dynamics; keep m=1 in pixel units
    R = float(ball.radius)
    I = 0.4 * m * R * R  # I = 2/5 m R^2

    vx, vy = ball.vx, ball.vy
    speed = math.hypot(vx, vy)

    # --- Sliding phase (Coulomb kinetic friction) ---
    sx, sy = _v_slip(ball)
    slip = math.hypot(sx, sy)

    if slip > MIN_SLIP:
        # From the document: |d/dt v_slip| = (7/2) μ_k g
        slip_drop = 3.5 * MU_K_SLIDE * GRAVITY * dt  # (7/2)=3.5
        if slip_drop >= slip:
            # Use an effective dt that kills slip exactly, then continue with rolling
            dt_eff = slip / (3.5 * MU_K_SLIDE * GRAVITY)
        else:
            dt_eff = dt

        # Direction opposite to slip
        ux = sx / slip
        uy = sy / slip

        # Friction force: F = -μ_k m g * u_slip
        Fx = -MU_K_SLIDE * m * GRAVITY * ux
        Fy = -MU_K_SLIDE * m * GRAVITY * uy

        # Linear update: dv = F/m * dt_eff
        ball.vx += (Fx / m) * dt_eff
        ball.vy += (Fy / m) * dt_eff

        # Angular update: dω = (r×F)/I * dt_eff, r = -R zhat
        # τ = (R*Fy, -R*Fx, 0)
        ball.wx += (R * Fy / I) * dt_eff
        ball.wy += (-R * Fx / I) * dt_eff

        _update_marker(ball, dt_eff)

        # If we consumed only part of dt, continue with rolling for the remainder
        dt_rem = dt - dt_eff
        if dt_rem > 1e-9:
            _apply_rolling(ball, dt_rem)
        return

    # --- Rolling phase (slip ~ 0) ---
    _apply_rolling(ball, dt)


def _apply_rolling(ball: Ball, dt: float) -> None:
    """Apply rolling resistance and keep rolling constraint."""
    if dt <= 0.0:
        return
    vx, vy = ball.vx, ball.vy
    v = math.hypot(vx, vy)
    R = float(ball.radius)

    if v >= MIN_SPEED:
        # Constant-magnitude rolling resistance opposite to v
        ax = -MU_R_ROLL * GRAVITY * (vx / v)
        ay = -MU_R_ROLL * GRAVITY * (vy / v)

        if ball.mass_offset:
            # First-order rolling model: gravity exerts a torque about the
            # cloth contact. Use the centered sphere's contact inertia, 7mR²/5.
            dx, dy, _ = ball.mass_offset_vector
            gravity_gain = GRAVITY / (1.4 * R)
            ax += gravity_gain * dx
            ay += gravity_gain * dy

        ball.vx += ax * dt
        ball.vy += ay * dt

    # Side spin decays slowly on cloth (phenomenological)
    ball.wz *= math.exp(-0.8 * dt)

    # Snap to rest if very small
    if math.hypot(ball.vx, ball.vy) < MIN_SPEED:
        ball.vx = ball.vy = 0.0
        if abs(ball.wz) < MIN_SPIN:
            ball.wz = 0.0

    # Maintain rolling constraint v_x = R ω_y, v_y = -R ω_x
    ball.wx = -ball.vy / R
    ball.wy = ball.vx / R
    _update_marker(ball, dt)


# ----------------------- Rail / jaw collisions -----------------------

def _apply_rail_impulse(ball: Ball, nx: float, ny: float) -> None:
    """Impulse model: restitution in normal + Coulomb friction in tangent, coupled to wz."""
    m = 1.0
    R = float(ball.radius)
    I = 0.4 * m * R * R

    # Unit normal and tangent
    n_len = math.hypot(nx, ny)
    if n_len == 0.0:
        return
    nx /= n_len
    ny /= n_len
    tx, ty = -ny, nx

    # Decompose velocity
    vn = ball.vx * nx + ball.vy * ny
    vt = ball.vx * tx + ball.vy * ty

    # Relative tangential speed at contact (only wz contributes for wall/segment)
    vrel_t = vt - ball.wz * R

    # Normal impulse (bounce)
    if vn >= 0.0:
        return  # separating
    Jn = -(1.0 + RAIL_RESTITUTION) * m * vn  # positive

    # Desired tangential impulse to stop slip at contact:
    # Effective mass along t: 1/m_eff = 1/m + R^2/I = 1 + 2.5 = 3.5 => m_eff = 2/7
    m_eff = 2.0 / 7.0 * m
    Jt_star = -m_eff * vrel_t

    # Coulomb limit
    Jt_max = MU_RAIL * abs(Jn)
    Jt = max(-Jt_max, min(Jt_max, Jt_star))

    # Apply impulses
    ball.vx += (Jn * nx + Jt * tx) / m
    ball.vy += (Jn * ny + Jt * ty) / m

    # Spin update (about z): Δwz = -R*Jt/I
    ball.wz += (-R * Jt / I)

    _update_marker(ball, 0.0)


def handle_wall_collision(ball: Ball, table: Table) -> None:
    """Collide with main rectangular rails (with middle pocket opening)."""
    in_middle_open_x = MIDDLE_MOUTH_LEFT_X <= ball.x <= MIDDLE_MOUTH_RIGHT_X

    # Left / right rails are only active between corner jaws
    if ball.x - ball.radius < table.left and 218 < ball.y < 778:
        ball.x = table.left + ball.radius
        _apply_rail_impulse(ball, nx=1.0, ny=0.0)
    elif ball.x + ball.radius > table.right and 218 < ball.y < 778:
        ball.x = table.right - ball.radius
        _apply_rail_impulse(ball, nx=-1.0, ny=0.0)

    # Top rail (disabled over middle opening)
    if (ball.y - ball.radius < table.top) and (not in_middle_open_x) and (240 < ball.x < 1365):
        ball.y = table.top + ball.radius
        _apply_rail_impulse(ball, nx=0.0, ny=1.0)
    # Bottom rail
    elif (ball.y + ball.radius > table.bottom) and (not in_middle_open_x) and (240 < ball.x < 1365):
        ball.y = table.bottom - ball.radius
        _apply_rail_impulse(ball, nx=0.0, ny=-1.0)


def handle_segment_collisions(ball: Ball, segments: List[RailSegment]) -> None:
    """Handle collisions against jaw segments."""
    for seg in segments:
        # Segment endpoints
        x1, y1, x2, y2 = seg.x1, seg.y1, seg.x2, seg.y2
        # Vector along segment
        sx = x2 - x1
        sy = y2 - y1
        seg_len2 = sx * sx + sy * sy
        if seg_len2 == 0:
            continue

        # Project ball center onto segment
        px = ball.x - x1
        py = ball.y - y1
        t = max(0.0, min(1.0, (px * sx + py * sy) / seg_len2))
        cx = x1 + t * sx
        cy = y1 + t * sy

        dx = ball.x - cx
        dy = ball.y - cy
        dist = math.hypot(dx, dy)
        if dist == 0.0:
            continue

        if dist < ball.radius:
            # Push out
            overlap = ball.radius - dist
            nx = dx / dist
            ny = dy / dist
            ball.x += nx * overlap
            ball.y += ny * overlap

            # Impulse
            _apply_rail_impulse(ball, nx=nx, ny=ny)




def handle_ball_ball_collisions(balls: List[Ball], restitution: float = BALL_RESTITUTION) -> None:
    """Resolve pairwise ball-ball collisions (equal-mass spheres in 2D).

    This is a pragmatic, stable impulse model:
      - positional separation to remove overlap
      - normal impulse with coefficient of restitution
    Spin-transfer during impact is intentionally omitted (the cloth model already
    visualizes spin via the marker; full tangential impulse is more involved).
    """
    n = len(balls)
    if n < 2:
        return

    for i in range(n):
        for j in range(i + 1, n):
            a = balls[i]
            b = balls[j]

            dx = b.x - a.x
            dy = b.y - a.y
            dist = math.hypot(dx, dy)
            min_dist = float(a.radius + b.radius)

            if dist <= 1e-9:
                # Prevent division-by-zero; choose an arbitrary but consistent normal.
                nx, ny = 1.0, 0.0
                dist = min_dist
            else:
                nx, ny = dx / dist, dy / dist

            # Collision occurs when spheres overlap or touch.
            if dist > min_dist:
                continue

            # --- Positional correction (split overlap) ---
            overlap = (min_dist - dist) if dist < min_dist else 0.0
            if overlap > 0.0:
                a.x -= nx * (overlap * 0.5)
                a.y -= ny * (overlap * 0.5)
                b.x += nx * (overlap * 0.5)
                b.y += ny * (overlap * 0.5)

            # --- Velocity impulse along normal ---
            rvx = b.vx - a.vx
            rvy = b.vy - a.vy
            vn = rvx * nx + rvy * ny

            # If balls are already separating, do not apply an impulse.
            if vn >= 0.0:
                continue

            # Equal masses m=1 => denom = 2
            j_imp = -(1.0 + restitution) * vn / 2.0
            ix = j_imp * nx
            iy = j_imp * ny

            a.vx -= ix
            a.vy -= iy
            b.vx += ix
            b.vy += iy

# ----------------------- Pockets / helpers -----------------------

def create_standard_pockets(table: Table, radius: float) -> List[Pocket]:
    mid_x = table.center_x
    return [
        Pocket(table.left, table.top, radius),
        Pocket(table.right, table.top, radius),
        Pocket(table.left, table.bottom, radius),
        Pocket(table.right, table.bottom, radius),
        Pocket(mid_x, table.top, radius),
        Pocket(mid_x, table.bottom, radius),
    ]


def is_ball_potted(ball: Ball, pockets: List[Pocket]) -> bool:
    for p in pockets:
        dx = ball.x - p.x
        dy = ball.y - p.y
        if math.hypot(dx, dy) < p.radius:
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
    ball.marker_z = 0.83
