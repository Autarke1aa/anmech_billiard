import pytest

from constants import MIN_SPEED
from entities import BallGroup, PlayerGroup
from rules import (
    create_eightball_state,
    all_balls_stopped,
    register_first_hit,
)
from entities import Ball


def test_create_eightball_state_layout(table):
    """Initial 8-ball state must contain cue ball + balls 1–15 with correct groups."""
    state = create_eightball_state(table)

    # 16 balls
    assert len(state.balls) == 16
    assert set(state.balls.keys()) == set(range(16))

    cue_info = state.balls[0]
    assert cue_info.group is BallGroup.CUE
    # Cue ball must start on the left side of the table, near the center vertically.
    assert cue_info.ball.y == pytest.approx(table.center_y)

    # Check one typical solid and one typical stripe, plus the eight ball.
    assert state.balls[1].group is BallGroup.SOLID
    assert state.balls[5].group is BallGroup.SOLID
    assert state.balls[9].group is BallGroup.STRIPE
    assert state.balls[13].group is BallGroup.STRIPE
    assert state.balls[8].group is BallGroup.EIGHT


def test_all_balls_stopped_true_when_all_stationary(game_state):
    """all_balls_stopped must be True when every ball has speed below MIN_SPEED."""
    # All balls are created with zero velocity in create_eightball_state.
    assert all_balls_stopped(game_state, MIN_SPEED) is True


def test_all_balls_stopped_false_when_one_ball_moves(game_state):
    """all_balls_stopped must be False if at least one ball moves fast enough."""
    moving_ball_info = game_state.balls[5]
    moving_ball = moving_ball_info.ball

    # Give it a velocity slightly above the threshold.
    moving_ball.vx = MIN_SPEED * 2.0
    moving_ball.vy = 0.0

    assert all_balls_stopped(game_state, MIN_SPEED) is False


def test_register_first_hit_records_ball_number(game_state):
    """register_first_hit must store the first non-cue ball number and ignore later hits."""
    cue_ball = game_state.balls[0].ball
    first_object_ball = game_state.balls[3].ball
    second_object_ball = game_state.balls[10].ball

    # First collision: cue with ball 3
    register_first_hit(game_state, cue_ball, first_object_ball)
    assert game_state.shot_log.first_hit == 3

    # Second collision: cue with ball 10 should not overwrite first_hit
    register_first_hit(game_state, cue_ball, second_object_ball)
    assert game_state.shot_log.first_hit == 3


def test_register_first_hit_ignores_collisions_without_object_balls(game_state):
    """register_first_hit must ignore collisions that involve only the cue ball."""
    cue_ball_1 = game_state.balls[0].ball
    cue_ball_2 = Ball(x=cue_ball_1.x, y=cue_ball_1.y)  # artificial second cue

    register_first_hit(game_state, cue_ball_1, cue_ball_2)
    assert game_state.shot_log.first_hit is None
