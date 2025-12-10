from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Dict, List, Optional

from constants import BALL_RADIUS
from entities import Ball, Table
from physics import reset_cue_ball


class BallGroup(Enum):
    """Logical group of a ball in 8-ball."""
    CUE = auto()
    SOLID = auto()
    STRIPE = auto()
    EIGHT = auto()


class PlayerGroup(Enum):
    """Assigned group for each player."""
    UNDECIDED = auto()
    SOLIDS = auto()
    STRIPES = auto()


@dataclass
class BallInfo:
    """Logical wrapper around a physical Ball."""
    number: int
    group: BallGroup
    ball: Ball
    pocketed: bool = False


@dataclass
class ShotLog:
    """Events that happen during a single shot."""
    first_hit: Optional[int] = None      # ball number
    pocketed: List[int] = field(default_factory=list)
    scratch: bool = False                # cue ball potted


@dataclass
class EightBallState:
    """High–level state for an 8-ball game."""
    table: Table
    balls: Dict[int, BallInfo]
    current_player: int = 0              # 0 or 1
    player_groups: List[PlayerGroup] = field(
        default_factory=lambda: [PlayerGroup.UNDECIDED,
                                 PlayerGroup.UNDECIDED]
    )
    game_over: bool = False
    winner: Optional[int] = None
    shot_log: ShotLog = field(default_factory=ShotLog)


def _rack_positions(table: Table) -> Dict[int, Ball]:
    """Return positions for a standard 8-ball rack.

    The rack apex is placed on the right half of the table, roughly
    on the center line. Positions are approximate, tuned for your
    current table geometry.
    """
    balls: Dict[int, Ball] = {}

    # Horizontal and vertical spacing between balls
    dx = 2.01 * BALL_RADIUS
    dy = 2.01 * BALL_RADIUS

    rack_x = table.center_x + 300
    rack_y = table.center_y

    # Triangle rows: 5, 4, 3, 2, 1
    number_layout = [
        [1, 14, 2, 15, 4],
        [10, 8, 11, 5],
        [13, 3, 12],
        [7, 9],
        [6],
    ]

    start_x = rack_x
    start_y = rack_y - 2 * dy

    n = 0
    for row_idx, row in enumerate(number_layout):
        y = start_y + row_idx * dy
        # center the row horizontally
        row_width = (len(row) - 1) * dx
        x0 = start_x - row_width / 2.0
        for col_idx, num in enumerate(row):
            x = x0 + col_idx * dx
            balls[num] = Ball(x=x, y=y, radius=BALL_RADIUS)
            n += 1

    return balls


def create_eightball_state(table: Table) -> EightBallState:
    """Create cue ball + full rack on the given table."""
    balls: Dict[int, BallInfo] = {}

    # Cue ball (0) — left half of the table
    cue_ball = Ball(
        x=table.center_x - 300,
        y=table.center_y,
        radius=BALL_RADIUS,
    )
    balls[0] = BallInfo(number=0, group=BallGroup.CUE, ball=cue_ball)

    # Rack balls
    rack_balls = _rack_positions(table)

    for num, ball in rack_balls.items():
        if num == 8:
            group = BallGroup.EIGHT
        elif 1 <= num <= 7:
            group = BallGroup.SOLID
        else:
            group = BallGroup.STRIPE

        balls[num] = BallInfo(number=num, group=group, ball=ball)

    return EightBallState(table=table, balls=balls)


def all_balls_stopped(state: EightBallState, min_speed: float) -> bool:
    """Return True if all non-pocketed balls have speed below min_speed."""
    v2_min = min_speed * min_speed
    for info in state.balls.values():
        if info.pocketed:
            continue
        vx = info.ball.vx
        vy = info.ball.vy
        if vx * vx + vy * vy > v2_min:
            return False
    return True


def register_first_hit(state: EightBallState, a: Ball, b: Ball) -> None:
    """Record which numbered object ball was first hit by the cue.

    The caller must pass every ball–ball collision once per pair.
    """
    if state.shot_log.first_hit is not None:
        return

    ids_to_numbers: Dict[int, int] = {
        id(info.ball): info.number for info in state.balls.values()
    }

    na = ids_to_numbers.get(id(a))
    nb = ids_to_numbers.get(id(b))

    if na is None or nb is None:
        return

    if na == 0 and nb != 0:
        state.shot_log.first_hit = nb
    elif nb == 0 and na != 0:
        state.shot_log.first_hit = na


def _player_target_group(state: EightBallState, player: int) -> Optional[BallGroup]:
    """Return which BallGroup this player is aiming to clear."""
    g = state.player_groups[player]
    if g == PlayerGroup.SOLIDS:
        return BallGroup.SOLID
    if g == PlayerGroup.STRIPES:
        return BallGroup.STRIPE
    return None


def _player_has_group_balls_left(state: EightBallState, player: int) -> bool:
    """Return True if player still has any balls of their group on the table."""
    target = _player_target_group(state, player)
    if target is None:
        return True  # table still open
    for info in state.balls.values():
        if info.group == target and not info.pocketed:
            return True
    return False


def resolve_shot(state: EightBallState) -> None:
    """Apply simplified 8-ball rules after one shot has finished."""
    if state.game_over:
        return

    cur = state.current_player
    opp = 1 - cur
    log = state.shot_log
    balls = state.balls

    pocketed = set(log.pocketed)
    cue_pocketed = 0 in pocketed
    eight_pocketed = 8 in pocketed

    target = _player_target_group(state, cur)
    foul = False
    turn_continues = False

    # First-contact rule
    if log.first_hit is None:
        foul = True
    else:
        first_info = balls[log.first_hit]
        first_group = first_info.group

        if target is None:
            # open table: cannot hit 8 first
            if first_group == BallGroup.EIGHT:
                foul = True
        else:
            shooting_at_8 = (
                not _player_has_group_balls_left(state, cur)
                and first_group == BallGroup.EIGHT
            )
            if not shooting_at_8 and first_group != target:
                foul = True

    # Scratch
    if cue_pocketed:
        foul = True

    # Early 8-ball
    if eight_pocketed and _player_has_group_balls_left(state, cur):
        state.game_over = True
        state.winner = opp
        # Ball positions are left as they are
        return

    # Assign groups if still open and no foul
    if target is None and not foul:
        solids_potted = any(
            balls[n].group == BallGroup.SOLID for n in pocketed
        )
        stripes_potted = any(
            balls[n].group == BallGroup.STRIPE for n in pocketed
        )
        if solids_potted ^ stripes_potted:
            if solids_potted:
                state.player_groups[cur] = PlayerGroup.SOLIDS
                state.player_groups[opp] = PlayerGroup.STRIPES
            else:
                state.player_groups[cur] = PlayerGroup.STRIPES
                state.player_groups[opp] = PlayerGroup.SOLIDS
            target = _player_target_group(state, cur)

    # Legal win on the 8-ball?
    if eight_pocketed and not foul:
        if not _player_has_group_balls_left(state, cur):
            state.game_over = True
            state.winner = cur
            return
        else:
            foul = True

    # Turn continuation rule
    if not foul:
        if target is None:
            turn_continues = any(
                balls[n].group in (BallGroup.SOLID, BallGroup.STRIPE)
                for n in pocketed
            )
        else:
            turn_continues = any(
                balls[n].group == target for n in pocketed
            )

    # Handle foul / switching players
    if foul:
        # Simplest ball in hand: reset cue to centre of the table
        cue_info = balls[0]
        reset_cue_ball(cue_info.ball, state.table)
        cue_info.pocketed = False
        state.current_player = opp
    elif not turn_continues:
        state.current_player = opp

    # Clear shot log for the next shot; the caller should also reset it.
