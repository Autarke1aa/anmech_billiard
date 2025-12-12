import math

import pytest

from constants import (
    BALL_RADIUS,
    TABLE_LEFT,
    TABLE_RIGHT,
    TABLE_TOP,
    TABLE_BOTTOM,
    RAIL_RESTITUTION,
)
from entities import Ball, RailSegment
from physics import (
    handle_wall_collision,
    handle_segment_collisions,
    is_ball_potted,
)


def test_handle_wall_collision_left_reflects_and_clamps(table):
    """Ball that crosses the left rail is moved inside and vx is reflected."""
    # Initial ball position slightly outside the left boundary, moving left.
    y_mid = (TABLE_TOP + TABLE_BOTTOM) / 2
    ball = Ball(
        x=TABLE_LEFT - 5,
        y=y_mid,
        vx=-200.0,
        vy=0.0,
        radius=BALL_RADIUS,
    )

    handle_wall_collision(ball, table)

    expected_x = TABLE_LEFT + BALL_RADIUS
    expected_vx = 200.0 * RAIL_RESTITUTION
    expected_vy = 0.0

    assert ball.x == pytest.approx(expected_x)
    assert ball.vx == pytest.approx(expected_vx)
    assert ball.vy == pytest.approx(expected_vy)


def test_handle_wall_collision_right_reflects_and_clamps(table):
    """Ball that crosses the right rail is moved inside and vx is reflected."""
    y_mid = (TABLE_TOP + TABLE_BOTTOM) / 2
    ball = Ball(
        x=TABLE_RIGHT + 5,
        y=y_mid,
        vx=150.0,
        vy=0.0,
        radius=BALL_RADIUS,
    )

    handle_wall_collision(ball, table)

    expected_x = TABLE_RIGHT - BALL_RADIUS
    expected_vx = -150.0 * RAIL_RESTITUTION

    assert ball.x == pytest.approx(expected_x)
    assert ball.vx == pytest.approx(expected_vx)


def test_handle_wall_collision_top_reflects_and_clamps(table):
    """Ball that crosses the top rail (outside middle pocket) is reflected in vy."""
    # Choose an x far from the middle mouth, so the rail is active.
    x_pos = (TABLE_LEFT + TABLE_RIGHT) / 2 - 300.0
    ball = Ball(
        x=x_pos,
        y=TABLE_TOP - 5,
        vx=0.0,
        vy=-120.0,
        radius=BALL_RADIUS,
    )

    handle_wall_collision(ball, table)

    expected_y = TABLE_TOP + BALL_RADIUS
    expected_vy = 120.0 * RAIL_RESTITUTION

    assert ball.y == pytest.approx(expected_y)
    assert ball.vy == pytest.approx(expected_vy)


def test_handle_wall_collision_bottom_reflects_and_clamps(table):
    """Ball that crosses the bottom rail (outside middle pocket) is reflected in vy."""
    x_pos = (TABLE_LEFT + TABLE_RIGHT) / 2 - 300.0
    ball = Ball(
        x=x_pos,
        y=TABLE_BOTTOM + 5,
        vx=0.0,
        vy=180.0,
        radius=BALL_RADIUS,
    )

    handle_wall_collision(ball, table)

    expected_y = TABLE_BOTTOM - BALL_RADIUS
    expected_vy = -180.0 * RAIL_RESTITUTION

    assert ball.y == pytest.approx(expected_y)
    assert ball.vy == pytest.approx(expected_vy)


def test_handle_segment_collisions_horizontal_segment():
    """Ball colliding with a horizontal segment must be pushed out and reflected."""
    # Segment is horizontal at y = 0 from x=-100 to x=100.
    segment = RailSegment(x1=-100.0, y1=0.0, x2=100.0, y2=0.0)

    # Ball is slightly above the segment, moving down.
    radius = 10
    ball = Ball(
        x=0.0,
        y=-5.0,
        vx=0.0,
        vy=100.0,
        radius=radius,
    )

    handle_segment_collisions(ball, [segment])

    # After collision, the distance from center to line y=0 must be equal to radius.
    # The line normal points (approximately) upward in this configuration.
    assert abs(ball.y) == pytest.approx(radius)

    # Velocity in normal direction (vy) must be reflected with RAIL_RESTITUTION.
    expected_vy = -100.0 * RAIL_RESTITUTION
    assert ball.vy == pytest.approx(expected_vy)
    # Tangential component (vx) should be unchanged.
    assert ball.vx == pytest.approx(0.0)


def test_is_ball_potted_true(pockets):
    """Ball inside a pocket radius should be considered potted."""
    pocket = pockets[0]
    # Place ball exactly at pocket center; it is clearly inside.
    ball = Ball(
        x=pocket.x,
        y=pocket.y,
        vx=0.0,
        vy=0.0,
    )

    assert is_ball_potted(ball, pockets) is True


def test_is_ball_potted_false(pockets):
    """Ball far from all pockets should not be considered potted."""
    # Place ball in the middle of the table.
    # All pockets are in the corners or at the middle of rails.
    ball = Ball(
        x=1000.0,
        y=500.0,
        vx=0.0,
        vy=0.0,
    )

    assert is_ball_potted(ball, pockets) is False
