from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Optional

from constants import BALL_RADIUS
from entities import Ball, Table, BallGroup, PlayerGroup, BallInfo, ShotLog, EightBallState, Achievement, PlayerStats
from physics import reset_cue_ball


def _rack_positions(table: Table) -> Dict[int, Ball]:
    """Return positions for a standard 8-ball rack."""
    balls: Dict[int, Ball] = {}

    R = BALL_RADIUS
    gap = 1.001  # tiny gap so sprites don't visually overlap

    # Correct triangular packing: base horizontal
    dy = R * gap              # spacing of centers within one row
    dx = math.sqrt(3.0) * R * gap   # spacing between rows

    rack_x = table.center_x + 200
    rack_y = table.center_y

    # Rows from base (5 balls) to apex (1 ball)
    number_layout: List[List[List]] = [
        [[0, 1]],
        [[-1, 14], [1, 10]],
        [[-2, 2], [0, 8], [2, 13]],
        [[-3, 15], [-1, 11], [1, 3], [3, 7]],
        [[-4, 4], [-2, 5], [0, 12], [2, 9], [4, 6]],
    ]

    for clm_idx in range(5):
        for bal in number_layout[clm_idx]:
            x = rack_x + clm_idx * dx
            y = rack_y + bal[0] * dy
            num = bal[1]
            balls[num] = Ball(y=y, x=x, radius=R)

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

    return EightBallState(
        table=table,
        balls=balls,
        player_stats=[PlayerStats(), PlayerStats()],
        achievements=[
            Achievement("Три в ряд", "Забей 3 шара подряд"),
        ]
    )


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


def _summarize_shot(state: EightBallState):
    """Compute basic flags for the last shot.

    Returns
    -------
    pocketed : set[int]
        Numbers of all balls potted on this shot.
    cue_pocketed : bool
        True if the cue ball was potted.
    eight_pocketed : bool
        True if the 8-ball was potted.
    """
    log = state.shot_log
    pocketed = set(log.pocketed)
    cue_pocketed = 0 in pocketed
    eight_pocketed = 8 in pocketed
    return pocketed, cue_pocketed, eight_pocketed


def _first_contact_is_foul(
    state: EightBallState,
    player: int,
    target: Optional[BallGroup],
) -> bool:
    """Apply the 'first contact' rule and return whether it is a foul."""
    log = state.shot_log
    balls = state.balls

    if log.first_hit is None:
        return True

    first_info = balls[log.first_hit]
    first_group = first_info.group

    if target is None:
        # Open table: you may not hit the 8-ball first.
        return first_group == BallGroup.EIGHT

    shooting_at_8 = (
        not _player_has_group_balls_left(state, player)
        and first_group == BallGroup.EIGHT
    )
    if not shooting_at_8 and first_group != target:
        return True

    return False


def _handle_early_eight_ball(
    state: EightBallState,
    cur: int,
    opp: int,
    eight_pocketed: bool,
) -> bool:
    """Handle the 'early 8-ball' loss condition.

    Returns True if the frame is over and the caller should return.
    """
    if eight_pocketed and _player_has_group_balls_left(state, cur):
        state.game_over = True
        state.winner = opp
        # Ball positions are left as they are.
        return True
    return False


def _assign_groups_if_open(
    state: EightBallState,
    cur: int,
    opp: int,
    pocketed: set[int],
    target: Optional[BallGroup],
    foul: bool,
) -> Optional[BallGroup]:
    """Assign SOLIDS/STRIPES to players if the table was open.

    Returns the updated target BallGroup for the current player.
    """
    if target is not None or foul:
        return target

    balls = state.balls
    solids_potted = any(
        balls[n].group == BallGroup.SOLID for n in pocketed
    )
    stripes_potted = any(
        balls[n].group == BallGroup.STRIPE for n in pocketed
    )

    # Only assign if exactly one type was potted.
    if solids_potted ^ stripes_potted:
        if solids_potted:
            state.player_groups[cur] = PlayerGroup.SOLIDS
            state.player_groups[opp] = PlayerGroup.STRIPES
        else:
            state.player_groups[cur] = PlayerGroup.STRIPES
            state.player_groups[opp] = PlayerGroup.SOLIDS
        return _player_target_group(state, cur)

    return target


def _handle_eight_ball_outcome(
    state: EightBallState,
    cur: int,
    eight_pocketed: bool,
    foul: bool,
) -> tuple[bool, bool]:
    """Handle winning or fouling on the 8-ball.

    Returns
    -------
    foul : bool
        Updated foul flag.
    frame_over : bool
        True if the frame ended (legal 8-ball pot).
    """
    if not eight_pocketed or foul:
        return foul, False

    if not _player_has_group_balls_left(state, cur):
        state.game_over = True
        state.winner = cur
        return foul, True

    # 8-ball potted but player still has group balls: foul.
    return True, False


def _turn_continues_after_shot(
    state: EightBallState,
    target: Optional[BallGroup],
    pocketed: set[int],
    foul: bool,
) -> bool:
    """Determine whether the current player keeps the turn."""
    if foul:
        return False

    balls = state.balls
    if target is None:
        return any(
            balls[n].group in (BallGroup.SOLID, BallGroup.STRIPE)
            for n in pocketed
        )

    return any(balls[n].group == target for n in pocketed)


def _apply_foul_and_turn_switch(
    state: EightBallState,
    foul: bool,
    turn_continues: bool,
    opp: int,
) -> None:
    """Apply foul consequences and switch players if needed."""
    balls = state.balls
    if foul:
        # Simplest ball in hand: reset cue to centre of the table
        cue_info = balls[0]
        reset_cue_ball(cue_info.ball, state.table)
        cue_info.pocketed = False
        state.current_player = opp
    elif not turn_continues:
        state.current_player = opp


def resolve_shot(state: EightBallState) -> None:
    """Apply simplified 8-ball rules after one shot has finished."""
    if state.game_over:
        return

    cur = state.current_player
    opp = 1 - cur

    pocketed, cue_pocketed, eight_pocketed = _summarize_shot(state)
    target = _player_target_group(state, cur)

    # First-contact rule.
    foul = _first_contact_is_foul(state, cur, target)

    # Scratch always makes the shot a foul.
    if cue_pocketed:
        foul = True

    # Early 8-ball: current player loses immediately.
    if _handle_early_eight_ball(state, cur, opp, eight_pocketed):
        return

    # Assign SOLIDS/STRIPES if the table was still open and there was no foul.
    target = _assign_groups_if_open(
        state=state,
        cur=cur,
        opp=opp,
        pocketed=pocketed,
        target=target,
        foul=foul,
    )

    # Handle legal win or foul outcome when the 8-ball is potted.
    foul, frame_over = _handle_eight_ball_outcome(
        state=state,
        cur=cur,
        eight_pocketed=eight_pocketed,
        foul=foul,
    )
    if frame_over:
        return

    # Decide whether the player keeps the turn.
    turn_continues = _turn_continues_after_shot(
        state=state,
        target=target,
        pocketed=pocketed,
        foul=foul,
    )

    # Apply foul consequences and possible turn switch.
    _apply_foul_and_turn_switch(
        state=state,
        foul=foul,
        turn_continues=turn_continues,
        opp=opp,
    )

    if not foul:
        pots_in_this_shot = len([n for n in pocketed if n != 0])
        
        if pots_in_this_shot > 0:
            state.player_stats[cur].current_streak += pots_in_this_shot
            state.player_stats[cur].total_pots += pots_in_this_shot
            
            three_in_a_row_achievement = state.achievements[0]
            if (state.player_stats[cur].current_streak >= 3 and 
                three_in_a_row_achievement.unlocked_by is None):
                three_in_a_row_achievement.unlocked_by = cur
                three_in_a_row_achievement.unlocked_time = None
        else:
            state.player_stats[cur].current_streak = 0
    else:
        state.player_stats[cur].current_streak = 0

    if not turn_continues:
        state.player_stats[cur].current_streak = 0
    # Clearing the shot log itself is handled by the caller (game loop).
