from __future__ import annotations

import math
from typing import Callable, List, Optional, Tuple

from constants import (
    BALL_CONTACT_FRICTION,
    BALL_RESTITUTION,
    CLOTH_ROLL_ACCEL,
    CLOTH_SLIDE_ACCEL,
    MIN_SPEED,
    RAIL_FRICTION,
    RAIL_RESTITUTION,
    SPIN_Z_DAMP,
    POCKET_RADIUS,
)
from entities import Ball, Pocket, Table

# Rigid sphere inertia factor: I = k * m * R^2 (k=2/5)
I_K: float = 2.0 / 5.0


def _quat_mul(a: Tuple[float, float, float, float], b: Tuple[float, float, float, float]) -> Tuple[float, float, float, float]:
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (
        aw * bw - ax * bx - ay * by - az * bz,
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
    )


def _quat_normalize(q: Tuple[float, float, float, float]) -> Tuple[float, float, float, float]:
    w, x, y, z = q
    n2 = w * w + x * x + y * y + z * z
    if n2 <= 0.0:
        return (1.0, 0.0, 0.0, 0.0)
    inv = n2 ** -0.5
    return (w * inv, x * inv, y * inv, z * inv)


def integrate_orientation(ball: Ball, dt: float) -> None:
    """Integrate ball orientation given angular velocity omega (world frame)."""
    # q_dot = 0.5 * Omega(ω) ⊗ q
    q = (ball.q_w, ball.q_x, ball.q_y, ball.q_z)
    wq = (0.0, ball.omega_x, ball.omega_y, ball.omega_z)
    q_dot = _quat_mul(wq, q)
    q_new = (
        q[0] + 0.5 * dt * q_dot[0],
        q[1] + 0.5 * dt * q_dot[1],
        q[2] + 0.5 * dt * q_dot[2],
        q[3] + 0.5 * dt * q_dot[3],
    )
    ball.q_w, ball.q_x, ball.q_y, ball.q_z = _quat_normalize(q_new)


def update_position(ball: Ball, dt: float) -> None:
    """Advance translational position."""
    ball.x += ball.vx * dt
    ball.y += ball.vy * dt


def apply_table_friction(ball: Ball, dt: float) -> None:
    """Model cloth friction that couples translation and spin.

    This replaces the old "hockey puck" exponential damping.

    - Compute slip velocity at the cloth contact point (bottom of the ball)
    - Apply a constant-magnitude deceleration against slip
    - Apply the corresponding torque to omega_x/omega_y
    - Apply weak damping to omega_z (side spin)
    """
    R = float(ball.radius)

    vx, vy = ball.vx, ball.vy
    ox, oy, oz = ball.omega_x, ball.omega_y, ball.omega_z

    # Slip velocity at the cloth contact point:
    # v_slip = v + ω × r,  r = (0, 0, -R)
    slip_x = vx - R * oy
    slip_y = vy + R * ox
    slip = math.hypot(slip_x, slip_y)

    # Side-spin damping (empirical)
    oz *= math.exp(-SPIN_Z_DAMP * dt)

    if slip > 1e-8:
        # Sliding friction: constant acceleration against slip
        ax = -CLOTH_SLIDE_ACCEL * (slip_x / slip)
        ay = -CLOTH_SLIDE_ACCEL * (slip_y / slip)

        # Integrate translation
        vx_new = vx + ax * dt
        vy_new = vy + ay * dt

        # If friction would reverse slip direction in this step, clamp to rolling
        # (prevents oscillations at small slip)
        slip_x_new = vx_new - R * oy
        slip_y_new = vy_new + R * ox
        if slip_x * slip_x_new + slip_y * slip_y_new < 0.0:
            # Enforce rolling without slip
            vx_new = R * oy
            vy_new = -R * ox

        # Torque from friction: τ = r × F, with F = m*a, m=1
        # τ = (R*ay, -R*ax, 0)
        # α = τ / I, I = k R^2
        inv_I = 1.0 / (I_K * R * R)
        alpha_x = (R * ay) * inv_I
        alpha_y = (-R * ax) * inv_I

        ox += alpha_x * dt
        oy += alpha_y * dt
        vx, vy = vx_new, vy_new
    else:
        # Near rolling: apply weak rolling resistance along velocity
        speed = math.hypot(vx, vy)
        if speed > 1e-8:
            ax = -CLOTH_ROLL_ACCEL * (vx / speed)
            ay = -CLOTH_ROLL_ACCEL * (vy / speed)
            vx = vx + ax * dt
            vy = vy + ay * dt

            # Keep rolling constraint approximately
            ox = -vy / R
            oy = vx / R

    # Stop threshold
    if math.hypot(vx, vy) < MIN_SPEED:
        vx = 0.0
        vy = 0.0
        # Additional damping when stopped
        ox *= 0.85
        oy *= 0.85
        oz *= 0.85
        if abs(ox) < 0.5:
            ox = 0.0
        if abs(oy) < 0.5:
            oy = 0.0
        if abs(oz) < 0.5:
            oz = 0.0

    ball.vx, ball.vy = vx, vy
    ball.omega_x, ball.omega_y, ball.omega_z = ox, oy, oz


def create_standard_pockets(table: Table, radius: float = POCKET_RADIUS) -> List[Pocket]:
    """6 pockets: 4 corners + 2 side pockets."""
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
    for pocket in pockets:
        if math.hypot(ball.x - pocket.x, ball.y - pocket.y) <= pocket.radius:
            return True
    return False


def handle_wall_collision(ball: Ball, table: Table, pockets: List[Pocket]) -> bool:
    """Resolve ball-rail collisions with cushion restitution and tangential friction.

    Returns True if a rail collision occurred.

    Pocket mouths are emulated by disabling the rail response close to pocket
    centres, allowing the ball to fall in.
    """
    R = float(ball.radius)

    # If close enough to any pocket centre, don't bounce (allows potting)
    for p in pockets:
        if math.hypot(ball.x - p.x, ball.y - p.y) <= (p.radius + 0.35 * R):
            return False

    hit = False

    # Left rail
    if ball.x - R < table.left:
        ball.x = table.left + R
        hit |= _cushion_bounce(ball, nx=1.0, ny=0.0)

    # Right rail
    if ball.x + R > table.right:
        ball.x = table.right - R
        hit |= _cushion_bounce(ball, nx=-1.0, ny=0.0)

    # Top rail
    if ball.y - R < table.top:
        ball.y = table.top + R
        hit |= _cushion_bounce(ball, nx=0.0, ny=1.0)

    # Bottom rail
    if ball.y + R > table.bottom:
        ball.y = table.bottom - R
        hit |= _cushion_bounce(ball, nx=0.0, ny=-1.0)

    return hit


def _cushion_bounce(ball: Ball, nx: float, ny: float) -> bool:
    """Bounce off an axis-aligned cushion; apply tangential friction and spin transfer."""
    # Normal/tangent
    tx, ty = -ny, nx

    vx, vy = ball.vx, ball.vy
    ox, oy, oz = ball.omega_x, ball.omega_y, ball.omega_z
    R = float(ball.radius)

    # Relative velocity at contact point on the cushion:
    # For cushions, treat the contact point as lying in-plane; tangential impulse couples to ωz.
    v_n = vx * nx + vy * ny
    v_t = vx * tx + vy * ty

    if v_n >= 0.0:
        return False

    # Normal impulse (mass=1)
    jn = -(1.0 + RAIL_RESTITUTION) * v_n

    # Tangential relative motion includes spin about z: contact point velocity from ωz is -ωz*R along tangent
    v_t_rel = v_t - oz * R

    # Effective mass for tangential at wall: 1/m_eff = 1 + R^2/I
    inv_I = 1.0 / (I_K * R * R)
    denom_t = 1.0 + (R * R) * inv_I  # = 1 + 5/2 = 3.5
    jt = -v_t_rel / denom_t

    # Coulomb limit
    max_jt = RAIL_FRICTION * jn
    if jt > max_jt:
        jt = max_jt
    elif jt < -max_jt:
        jt = -max_jt

    # Apply impulses: v += J (since wall is infinite mass; impulse on ball is +)
    vx += jn * nx + jt * tx
    vy += jn * ny + jt * ty

    # Spin about z changes from tangential impulse
    # Δωz = - (R*jt)/I
    oz -= (R * jt) * inv_I

    ball.vx, ball.vy = vx, vy
    ball.omega_x, ball.omega_y, ball.omega_z = ox, oy, oz
    return True


def handle_ball_collisions(
    balls: List[Ball],
    on_collision: Optional[Callable[[Ball, Ball], None]] = None,
) -> None:
    """Resolve collisions with normal restitution and tangential friction.

    Uses a rigid-sphere impulse model (equal masses).
    """
    n = len(balls)
    if n <= 1:
        return

    for i in range(n):
        a = balls[i]
        for j in range(i + 1, n):
            b = balls[j]

            dx = b.x - a.x
            dy = b.y - a.y
            dist2 = dx * dx + dy * dy
            min_dist = a.radius + b.radius
            if dist2 <= 0.0 or dist2 >= min_dist * min_dist:
                continue

            dist = math.sqrt(dist2)
            nx = dx / dist
            ny = dy / dist

            # Separate overlap
            overlap = min_dist - dist
            a.x -= 0.5 * overlap * nx
            a.y -= 0.5 * overlap * ny
            b.x += 0.5 * overlap * nx
            b.y += 0.5 * overlap * ny

            # Tangent
            tx, ty = -ny, nx

            # Contact point velocities (include ωz contribution)
            # For 2D impulse model, ωx/ωy contribute weakly at the contact; we neglect those here.
            # ωz produces tangential surface speed of +/- ωz*R at the contact.
            Ra = float(a.radius)
            Rb = float(b.radius)

            # Relative translational velocity
            rvx = b.vx - a.vx
            rvy = b.vy - a.vy

            g_n = rvx * nx + rvy * ny
            if g_n >= 0.0:
                continue

            # Normal impulse (equal masses, m=1): jn = -(1+e)*g_n / 2
            jn = -(1.0 + BALL_RESTITUTION) * g_n * 0.5

            # Tangential relative velocity at contact includes spin contributions.
            # At contact: v_t_surface = ωz*R (sign differs for each ball)
            g_t = (rvx * tx + rvy * ty) - (a.omega_z * Ra + b.omega_z * Rb)

            inv_Ia = 1.0 / (I_K * Ra * Ra)
            inv_Ib = 1.0 / (I_K * Rb * Rb)

            # Effective denominator for tangential (equal masses): 2 + Ra^2/Ia + Rb^2/Ib
            denom_t = 2.0 + (Ra * Ra) * inv_Ia + (Rb * Rb) * inv_Ib
            jt = -g_t / denom_t

            # Coulomb limit
            max_jt = BALL_CONTACT_FRICTION * jn
            if jt > max_jt:
                jt = max_jt
            elif jt < -max_jt:
                jt = -max_jt

            # Apply impulses
            a.vx -= jn * nx + jt * tx
            a.vy -= jn * ny + jt * ty
            b.vx += jn * nx + jt * tx
            b.vy += jn * ny + jt * ty

            # Spin update around z
            a.omega_z -= (Ra * jt) * inv_Ia
            b.omega_z -= (Rb * jt) * inv_Ib

            if on_collision is not None:
                on_collision(a, b)


def handle_table_collisions(ball: Ball, table: Table, pockets: List[Pocket]) -> bool:
    """
    Backward-compatible alias used by game.py.

    In this rewrite, rail/table collision resolution is implemented in
    handle_wall_collision().
    """
    return handle_wall_collision(ball, table, pockets)


def reset_cue_ball(ball: Ball, table: Table) -> None:
    ball.x = table.center_x - 320
    ball.y = table.center_y
    ball.reset_motion()


def compute_shot_velocity(
    cue_ball_pos: Tuple[float, float],
    aim_pos: Tuple[float, float],
    power_scale: float,
) -> Tuple[float, float]:
    # Kept for backward compatibility; the game now uses aiming_angle + shot_power.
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
