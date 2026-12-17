import math
from dataclasses import dataclass
from typing import List, Tuple

from pygame.math import Vector3

from constants import (
    BALL_RESTITUTION,
    GRAVITY,
    MIN_SLIP,
    MU_K_SLIDE,
    MU_RAIL,
    RAIL_RESTITUTION,
    ROLLING_DAMPING_RATE,
    ROLLING_DAMPING_REFERENCE_SPEED,
    MIDDLE_MOUTH_LEFT_X,
    MIDDLE_MOUTH_RIGHT_X,
)
from entities import Ball, Pocket, RailSegment, Table


_UP = Vector3(0, 0, 1)
_X = Vector3(1, 0, 0)
_Y = Vector3(0, 1, 0)


@dataclass(frozen=True)
class _MassProperties:
    """Unit mass: a uniform sphere and a point ballast at half the radius."""

    axis: Vector3
    offset: Vector3
    cloth_arm: Vector3
    axial_inertia: float
    transverse_inertia: float

    @classmethod
    def from_ball(cls, ball: Ball) -> "_MassProperties":
        axis = Vector3(ball.marker_x, ball.marker_y, ball.marker_z).normalize()
        ballast_radius = ball.radius / 2
        ballast_fraction = ball.mass_offset / ballast_radius
        axial = 0.4 * (1 - ballast_fraction) * ball.radius**2
        transverse = axial + ballast_fraction * (1 - ballast_fraction) * ballast_radius**2
        offset = ball.mass_offset * axis
        return cls(axis, offset, -ball.radius * _UP - offset, axial, transverse)

    def angular_momentum(self, omega: Vector3) -> Vector3:
        axial = self.axis * self.axis.dot(omega)
        return self.axial_inertia * axial + self.transverse_inertia * (omega - axial)

    def angular_velocity(self, momentum: Vector3) -> Vector3:
        axial = self.axis * self.axis.dot(momentum)
        return axial / self.axial_inertia + (momentum - axial) / self.transverse_inertia

    def cloth_response(self, impulse: Vector3) -> Vector3:
        """Change in cloth contact velocity per impulse, with unit mass."""
        spin = self.angular_velocity(self.cloth_arm.cross(impulse))
        return impulse + spin.cross(self.cloth_arm)

    def planar_impact(self, arm: Vector3, impulse: Vector3) -> Tuple[Vector3, Vector3]:
        """Velocity changes at C and in spin, including vertical table support."""
        spin = self.angular_velocity(arm.cross(impulse))
        center = impulse - spin.cross(self.offset)
        support = -center.z / self.cloth_response(_UP).z
        spin += self.angular_velocity(self.cloth_arm.cross(support * _UP))
        return impulse + support * _UP - spin.cross(self.offset), spin


def update_position(ball: Ball, dt: float) -> None:
    """Advance the geometric center using its current velocity."""
    ball.x += ball.vx * dt
    ball.y += ball.vy * dt


def _cloth_impulse(body: _MassProperties, free_contact: Vector3) -> Vector3:
    """Project predicted contact velocity with a Coulomb-limited impulse."""
    x = body.cloth_response(_X)
    y = body.cloth_response(_Y)
    z = body.cloth_response(_UP)

    # Eliminate the normal impulse first, since the table fixes the height of C.
    normal_only = -free_contact.z / z.z
    slip = free_contact + normal_only * z
    xx = x.x - z.x * x.z / z.z
    xy = y.x - z.x * y.z / z.z
    yy = y.y - z.y * y.z / z.z
    det = xx * yy - xy * xy
    jx = (xy * slip.y - yy * slip.x) / det
    jy = (xy * slip.x - xx * slip.y) / det
    jz = normal_only - (x.z * jx + y.z * jy) / z.z
    if math.hypot(jx, jy) <= MU_K_SLIDE * max(0.0, jz):
        return Vector3(jx, jy, jz)

    # An enforced downward reaction keeps C in the plane but supplies no grip.
    if normal_only <= 0.0:
        return normal_only * _UP

    tangent = Vector3(slip.x, slip.y, 0).normalize()
    impulse_direction = _UP - MU_K_SLIDE * tangent
    normal = -free_contact.z / body.cloth_response(impulse_direction).z
    return normal * impulse_direction


def apply_friction(ball: Ball, dt: float) -> None:
    """Advance the supported rigid body's velocity and orientation over one step."""
    if dt <= 0.0:
        return

    body = _MassProperties.from_ball(ball)
    velocity = Vector3(ball.vx, ball.vy, 0.0)
    omega = Vector3(ball.wx, ball.wy, ball.wz)
    momentum = body.angular_momentum(omega)
    mass_velocity = velocity + omega.cross(body.offset)
    contact = mass_velocity + omega.cross(body.cloth_arm)
    rolling = contact.length_squared() <= MIN_SLIP**2
    acceleration = -GRAVITY * _UP
    torque = Vector3()
    if rolling:
        damping = ROLLING_DAMPING_RATE * ball.radius**2  # m = 1
        minimum_torque = damping * ROLLING_DAMPING_REFERENCE_SPEED

        # Find the impulses that would bring both v_G and angular momentum to zero.
        stop_impulse = -mass_velocity - dt * acceleration
        stop_couple = -momentum - body.cloth_arm.cross(stop_impulse)
        holding_torque = body.cloth_arm.cross(acceleration).length()
        if (
            holding_torque <= minimum_torque
            and stop_couple.length() <= minimum_torque * dt
            and stop_impulse.z >= 0.0
            and math.hypot(stop_impulse.x, stop_impulse.y) <= MU_K_SLIDE * stop_impulse.z
        ):
            ball.set_velocity(0.0, 0.0)
            ball.set_spin(0.0, 0.0, 0.0)
            return

        speed = omega.length()
        if speed > 1e-12:
            torque = -max(damping, minimum_torque / speed) * omega
        elif stop_couple.length_squared():
            # At a turning point use the direction that opposes incipient motion.
            torque = minimum_torque * (stop_couple / stop_couple.length())

    alpha = body.angular_velocity(torque - omega.cross(momentum))
    contact_acceleration = (
        acceleration + alpha.cross(body.cloth_arm) - omega.cross(omega.cross(body.offset))
    )
    impulse = _cloth_impulse(body, contact + dt * contact_acceleration)

    mass_velocity += dt * acceleration + impulse
    momentum += dt * torque + body.cloth_arm.cross(impulse)
    # Use the midpoint angular velocity to turn the ballast axis, then recover
    # angular velocity from momentum with the inertia at the new orientation.
    turn = (omega + body.angular_velocity(momentum)) * (0.5 * dt)
    angle = turn.length()
    if angle > 1e-12:
        ball.marker_x, ball.marker_y, ball.marker_z = body.axis.rotate_rad(angle, turn / angle)
        body = _MassProperties.from_ball(ball)
    omega = body.angular_velocity(momentum)
    velocity = mass_velocity - omega.cross(body.offset)

    ball.set_velocity(velocity.x, velocity.y)
    ball.set_spin(*omega)


def _apply_rail_impulse(ball: Ball, nx: float, ny: float) -> None:
    """Resolve normal restitution and tangential grip at a cushion."""
    normal = Vector3(nx, ny, 0.0)
    if not normal.length_squared():
        return
    normal = normal.normalize()
    tangent = _UP.cross(normal)
    body = _MassProperties.from_ball(ball)
    radial = -ball.radius * normal
    arm = radial - body.offset
    omega = Vector3(ball.wx, ball.wy, ball.wz)
    contact = Vector3(ball.vx, ball.vy, 0.0) + omega.cross(radial)
    vn = contact.dot(normal)
    if vn >= 0.0:
        return

    dv_n, dw_n = body.planar_impact(arm, normal)
    dv_t, dw_t = body.planar_impact(arm, tangent)
    response_n = dv_n + dw_n.cross(radial)
    response_t = dv_t + dw_t.cross(radial)
    kn = response_n.dot(normal)
    knt = response_t.dot(normal)
    kt = response_t.dot(tangent)
    target_n = -(1 + RAIL_RESTITUTION) * vn
    target_t = -contact.dot(tangent)
    det = kn * kt - knt * knt
    jn = (kt * target_n - knt * target_t) / det
    jt = (kn * target_t - knt * target_n) / det
    if abs(jt) > MU_RAIL * jn:
        ratio = math.copysign(MU_RAIL, jt)
        jn = target_n / (kn + ratio * knt)
        jt = ratio * jn

    dv = jn * dv_n + jt * dv_t
    ball.set_velocity(ball.vx + dv.x, ball.vy + dv.y)
    ball.set_spin(*(omega + jn * dw_n + jt * dw_t))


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
    """Apply a normal impulse at the two spherical surfaces."""
    for i, a in enumerate(balls):
        for b in balls[i + 1:]:
            delta = Vector3(b.x - a.x, b.y - a.y, 0.0)
            distance = delta.length()
            contact_distance = a.radius + b.radius
            if distance > contact_distance:
                continue

            normal = delta / distance if distance > 1e-9 else _X
            correction = 0.5 * (contact_distance - distance) * normal
            a.x -= correction.x
            a.y -= correction.y
            b.x += correction.x
            b.y += correction.y

            # Spin about C gives no normal velocity at a spherical surface.
            approaching = (b.vx - a.vx) * normal.x + (b.vy - a.vy) * normal.y
            if approaching >= 0.0:
                continue

            body_a = _MassProperties.from_ball(a)
            body_b = _MassProperties.from_ball(b)
            radial_a, radial_b = a.radius * normal, -b.radius * normal
            dv_a, dw_a = body_a.planar_impact(radial_a - body_a.offset, -normal)
            dv_b, dw_b = body_b.planar_impact(radial_b - body_b.offset, normal)
            response = (dv_b - dv_a).dot(normal)
            impulse = -(1 + restitution) * approaching / response
            a.set_velocity(a.vx + impulse * dv_a.x, a.vy + impulse * dv_a.y)
            b.set_velocity(b.vx + impulse * dv_b.x, b.vy + impulse * dv_b.y)
            a.set_spin(*(Vector3(a.wx, a.wy, a.wz) + impulse * dw_a))
            b.set_spin(*(Vector3(b.wx, b.wy, b.wz) + impulse * dw_b))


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
    ball.reset_motion()
