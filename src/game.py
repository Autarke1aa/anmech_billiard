import sys
from typing import Dict, List, Optional, Tuple
import pygame
import math

from constants import (
    BALL_RADIUS,
    CUEBALL_IMAGE_PATH,
    CUE_IMAGE_PATH,
    DEBUG_OVERLAYS,
    FPS,
    FRICTION_COEFF,
    MIN_SPEED,
    POCKET_RADIUS,
    POWER_SCALE,
    SHOW_CURSOR,
    TABLE_BOTTOM,
    TABLE_LEFT,
    TABLE_RIGHT,
    TABLE_TOP,
    TABLE_IMAGE_PATH,
    WINDOW_SIZE,
    MAX_POWER,
    MIN_POWER,
    POWER_INCREMENT,
    STRIPE_BALL_PATH,
    SOLID_BALL_PATH,
    EIGHT_BALL_PATH,
    ACHIEVEMENT_DISPLAY_TIME
)
from entities import Ball, RailSegment, Table, PlayerGroup
from physics import (
    apply_friction,
    compute_shot_velocity,
    create_standard_pockets,
    handle_segment_collisions,
    handle_wall_collision,
    is_ball_potted,
    reset_cue_ball,
    update_position,
    handle_ball_collisions,
)
from ui import (
    draw_ball,
    draw_calibration_points,
    draw_mouse_coords,
    draw_playfield_debug,
    draw_pockets_debug,
    draw_rail_segments_debug,
    draw_table,
    draw_potted_message,
    draw_cue,
    draw_power_indicator,
    draw_object_ball,
    draw_info_button,
    draw_info_panel,
    draw_achievement
)
from rules import (
    BallGroup,
    BallInfo,
    EightBallState,
    ShotLog,
    all_balls_stopped,
    create_eightball_state,
    register_first_hit,
    resolve_shot,
)

from sound_manager import SoundManager


def run() -> None:
    """Main game loop.

    Initializes Pygame, loads resources, creates table and cue ball, then runs
    the event / update / render loop until the user closes the window.
    """
    pygame.init()
    pygame.mixer.quit()

    # Sound settings
    pygame.mixer.pre_init(
        frequency=44100,
        size=-16,
        channels=2,
        buffer=1024
    )
    pygame.mixer.init()

    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Billiard Game – rails & jaws")
    clock = pygame.time.Clock()

    sound_manager = SoundManager()

    # images
    try:
        table_image_raw = pygame.image.load(TABLE_IMAGE_PATH).convert()
    except pygame.error as exc:
        print(f"Could not load table image '{TABLE_IMAGE_PATH}': {exc}")
        pygame.quit()
        sys.exit(1)

    table_image = pygame.transform.smoothscale(table_image_raw, WINDOW_SIZE)

    try:
        cue_raw = pygame.image.load(CUE_IMAGE_PATH).convert_alpha()
    except pygame.error as exc:
        print(f"Could not load cue image '{CUE_IMAGE_PATH}': {exc}")
        pygame.quit()
        sys.exit(1)

    cue_image = pygame.transform.smoothscale(cue_raw, (800, 150))

    try:
        cueball_raw = pygame.image.load(CUEBALL_IMAGE_PATH).convert_alpha()
    except pygame.error as exc:
        print(f"Could not load cueball image '{CUEBALL_IMAGE_PATH}': {exc}")
        pygame.quit()
        sys.exit(1)

    cueball_image = pygame.transform.smoothscale(
        cueball_raw,
        (BALL_RADIUS * 2, BALL_RADIUS * 2),
    )

    ball_images: Dict[int, pygame.Surface] = {}
    for number in range(1, 16):
        if number == 8:
            path = EIGHT_BALL_PATH
        elif number < 8:
            path = STRIPE_BALL_PATH
        else:
            path = SOLID_BALL_PATH

        try:
            raw = pygame.image.load(path).convert_alpha()
        except pygame.error as exc:
            print(f"Could not load object ball image '{path}': {exc}")
            pygame.quit()
            sys.exit(1)

        image = pygame.transform.smoothscale(
            raw, (BALL_RADIUS * 2, BALL_RADIUS * 2),)
        ball_images[number] = image

    font = pygame.font.SysFont(None, 28)
    coord_font = pygame.font.SysFont(None, 22)  # for mouse coordinates

    # Info button in the bottom-left corner
    info_button_rect = pygame.Rect(20, WINDOW_SIZE[1] - 60, 90, 30)
    show_info = False

    table = Table(
        left=TABLE_LEFT,
        right=TABLE_RIGHT,
        top=TABLE_TOP,
        bottom=TABLE_BOTTOM,
    )

    # Full 8-ball state: cue ball + rack
    state: EightBallState = create_eightball_state(table)
    cue_ball: Ball = state.balls[0].ball

    pockets = create_standard_pockets(table, POCKET_RADIUS)

    rail_segments: List[RailSegment] = [
        # Jaws (rail segments) for all the pockets

        # MIDDLE POCKETS (top and bottom)
        # Top middle pocket
        RailSegment(736, 158, 749, 149),  # left jaw, top
        RailSegment(864, 158, 853, 151),  # right jaw, top

        # Bottom middle pocket
        RailSegment(736, 838, 750, 849),  # left jaw, bottom
        RailSegment(864, 838, 850, 849),  # right jaw, bottom

        # CORNER POCKETS
        # Top left corner pocket
        RailSegment(170, 216, 141, 194),  # left jaw
        RailSegment(238, 155, 218, 126),  # right jaw

        # Top right corner pocket
        RailSegment(1363, 155, 1382, 128),  # left jaw
        RailSegment(1427, 220, 1457, 192),  # right jaw

        # Bottom left corner pocket
        RailSegment(170, 780, 140, 805),  # left jaw
        RailSegment(242, 841, 218, 874),  # right jaw

        # Bottom right corner pocket
        RailSegment(1360, 840, 1380, 870),  # left jaw
        RailSegment(1427, 780, 1460, 807),  # right jaw
    ]

    aiming_angle: float = 0.0  # Angle in radians
    shot_power: float = MIN_POWER  # Initial shot power

    last_potted_time: Optional[float] = None
    last_potted_text: Optional[str] = None
    POT_MESSAGE_DURATION: float = 1.0

    # Sound parameters
    last_collision_time = 0.0
    last_ball_hit_time = 0.0
    BALL_HIT_COOLDOWN = 0.02
    COLLISION_COOLDOWN = 0.05

    # points where you right-clicked (for calibration)
    calibration_points: List[Tuple[int, int]] = []
    running = True
    total_time = 0.0
    shot_in_progress: bool = False

    # Achievements
    achievement_display_start: Optional[float] = None
    achievement_display_progress: float = 0.0
    achievement_just_unlocked: bool = False

    while running:
        dt_ms = clock.tick(FPS)
        dt = dt_ms / 1000.0
        total_time += dt

        # Achievements
        three_in_a_row_achievement = state.achievements[0]
        if (three_in_a_row_achievement.unlocked_by is not None and
            three_in_a_row_achievement.unlocked_time is None and
                not achievement_just_unlocked):
            # Acievement unlocked
            three_in_a_row_achievement.unlocked_time = total_time
            achievement_display_start = total_time
            achievement_display_progress = 0.0
            achievement_just_unlocked = True
            sound_manager.play_achievement()  # Playing sound

        if achievement_display_start is not None:
            elapsed = total_time - achievement_display_start
            achievement_display_progress = min(elapsed / 0.5, 1.0)

            if elapsed > ACHIEVEMENT_DISPLAY_TIME:
                achievement_display_start = None
                achievement_display_progress = 0.0

        # EVENT HANDLING
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    is_muted = sound_manager.toggle_mute()
                    print(f"Звук {'выключен' if is_muted else 'включен'}")

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and info_button_rect.collidepoint(event.pos):
                    show_info = not show_info
                    continue

                # RIGHT CLICK: calibration point
                if event.button == 3:
                    x, y = event.pos
                    calibration_points.append((x, y))
                    print(f"CALIBRATION CLICK at (x={x}, y={y})")
                    continue

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and not state.game_over:
                    # If we released on the info button, do not shoot
                    if info_button_rect.collidepoint(event.pos):
                        continue

                    # Start a new shot only if the cue ball is at rest
                    if (cue_ball.vx, cue_ball.vy) == (0.0, 0.0):
                        vx = math.cos(aiming_angle) * shot_power
                        vy = math.sin(aiming_angle) * shot_power
                        cue_ball.set_velocity(vx, vy)

                        shot_in_progress = True
                        state.shot_log = ShotLog()

                        # Воспроизводим звук удара кием СРАЗУ
                        mouse_x, mouse_y = pygame.mouse.get_pos()
                        distance = ((mouse_x - cue_ball.x) ** 2 +
                                    (mouse_y - cue_ball.y) ** 2) ** 0.5
                        power_factor = min(distance / 300.0, 1.0)
                        sound_manager.play_cue_hit(power_factor)

                        shot_power = MIN_POWER

            elif event.type == pygame.MOUSEMOTION:
                # Updating the aiming angle
                if (cue_ball.vx, cue_ball.vy) == (0.0, 0.0):
                    mouse_x, mouse_y = event.pos
                    dx = mouse_x - cue_ball.x
                    dy = mouse_y - cue_ball.y
                    aiming_angle = math.atan2(dy, dx)

            elif event.type == pygame.MOUSEWHEEL:
                # Regulating the shot power
                if (cue_ball.vx, cue_ball.vy) == (0.0, 0.0):
                    if event.y > 0:  # Scroll up for bigger shot power
                        shot_power = min(
                            shot_power + POWER_INCREMENT, MAX_POWER)
                    elif event.y < 0:  # Scroll down for smaller shot power
                        shot_power = max(
                            shot_power - POWER_INCREMENT, MIN_POWER)

        # PHYSICS UPDATE
        if shot_in_progress:
            # Update all non-pocketed balls
            for info in state.balls.values():
                if info.pocketed:
                    continue

                ball = info.ball
                old_vx, old_vy = ball.vx, ball.vy
                update_position(ball, dt)
                apply_friction(ball, FRICTION_COEFF, dt, MIN_SPEED)
                handle_wall_collision(ball, table)
                handle_segment_collisions(ball, rail_segments)

                # Проверяем столкновение с бортом для каждого шара
                if (old_vx != ball.vx or old_vy != ball.vy) and total_time - last_collision_time > COLLISION_COOLDOWN:
                    # Вычисляем скорость удара
                    impact_speed = ((old_vx - ball.vx) ** 2 +
                                    (old_vy - ball.vy) ** 2) ** 0.5
                    if impact_speed > 50:  # Минимальная скорость для звука
                        sound_manager.play_rail_hit(impact_speed / 1000.0)
                        last_collision_time = total_time

                if is_ball_potted(ball, pockets):
                    info.pocketed = True
                    state.shot_log.pocketed.append(info.number)
                    if info.group is BallGroup.CUE:
                        state.shot_log.scratch = True
                        # Воспроизводим звук попадания в лузу для каждого забитого шара
                    sound_manager.play_pocket()

            # Ball–ball collisions, with callback for first hit
            active_balls = [
                info.ball for info in state.balls.values()
                if not info.pocketed
            ]

            def on_ball_collision(a: Ball, b: Ball) -> None:
                """Коллбэк для обработки соударения шаров"""
                register_first_hit(state, a, b)

                # Воспроизведение звука соударения шаров
                nonlocal last_ball_hit_time, total_time
                if total_time - last_ball_hit_time > BALL_HIT_COOLDOWN:
                    # Вычисляем относительную скорость для определения громкости
                    rel_velocity = math.hypot(a.vx - b.vx, a.vy - b.vy)
                    # Нормализуем громкость (максимум при скорости 1000 пикселей/сек)
                    volume_factor = min(rel_velocity / 1000.0, 1.0)
                    sound_manager.play_ball_hit(volume_factor)
                    last_ball_hit_time = total_time

            handle_ball_collisions(
                active_balls,
                on_collision=on_ball_collision,
            )

            # Check end of shot
            if all_balls_stopped(state, MIN_SPEED):
                shot_in_progress = False

                # Reset last message by default
                last_potted_time = None
                last_potted_text = None

                # Apply rules (may set game_over and winner)
                resolve_shot(state)

                if state.shot_log.pocketed:
                    last_potted_time = total_time

                    # 8-ball potted and game decided
                    if (
                        8 in state.shot_log.pocketed
                        and state.game_over
                        and state.winner is not None
                    ):
                        last_potted_text = (
                            f"BLACK BALL POTTED – PLAYER {state.winner + 1} WON"
                        )
                    # Otherwise, just a scratch message
                    elif state.shot_log.scratch:
                        last_potted_text = "Cue ball potted – reset to center"

                # Cue ball may have been reset; refresh shortcut
                cue_ball = state.balls[0].ball

                # Clear log for next shot
                state.shot_log = ShotLog()

        # RENDER
        draw_table(screen, table_image)

        # DEBUG OVERLAYS
        if DEBUG_OVERLAYS:
            draw_playfield_debug(screen, table)
            draw_pockets_debug(screen, pockets)
            draw_rail_segments_debug(screen, rail_segments)

        # Draw all balls
        for info in state.balls.values():
            if info.pocketed:
                continue

            if info.number == 0:
                # Cue ball uses its own sprite
                draw_ball(screen, info.ball, cueball_image)
            else:
                # Object balls 1–15 use individual sprites from assets
                image = ball_images.get(info.number)
                if image is not None:
                    draw_object_ball(screen, info.ball, image)
                else:
                    # Fallback: draw nothing if the image is missing
                    pass

        # Draw cue and power bar only when not moving
        if not shot_in_progress and (cue_ball.vx, cue_ball.vy) == (0.0, 0.0):
            draw_cue(
                screen,
                cue_image,
                cue_ball,
                aiming_angle,
                shot_power,
                MAX_POWER,
            )
            draw_power_indicator(
                screen,
                font,
                shot_power,
                MIN_POWER,
                MAX_POWER,
            )

        if last_potted_time is not None and last_potted_text is not None:
            # If the game is over, keep the message; otherwise, hide after a delay
            if state.game_over or (total_time - last_potted_time < POT_MESSAGE_DURATION):
                draw_potted_message(
                    screen,
                    font,
                    last_potted_text,
                )
            else:
                last_potted_time = None
                last_potted_text = None

        # Info button + optional info panel
        draw_info_button(screen, font, info_button_rect, show_info)
        if show_info:
            draw_info_panel(screen, font)

        # draw mouse coordinates overlay
        if SHOW_CURSOR:
            draw_mouse_coords(screen, coord_font)

        # Achievement display
        if (achievement_display_start is not None and
                three_in_a_row_achievement.unlocked_by is not None):

            elapsed = total_time - achievement_display_start
            if elapsed > ACHIEVEMENT_DISPLAY_TIME - 0.5:
                hide_progress = (
                    elapsed - (ACHIEVEMENT_DISPLAY_TIME - 0.5)) / 0.5
                display_progress = 1.0 - hide_progress
            else:
                display_progress = achievement_display_progress

            draw_achievement(
                screen,
                font,
                three_in_a_row_achievement.unlocked_by,
                three_in_a_row_achievement.name,
                three_in_a_row_achievement.description,
                display_progress
            )

         # --- HUD: show potted ball counts for each player ---
        solids_potted = sum(
            1 for i in range(1, 8)
            if state.balls[i].pocketed
        )
        stripes_potted = sum(
            1 for i in range(9, 16)
            if state.balls[i].pocketed
        )

        player0_group = state.player_groups[1]
        player1_group = state.player_groups[0]

        # Count remaining balls for each player (only after groups assigned)
        def remaining(player_group):
            if player_group == PlayerGroup.SOLIDS:
                return 7 - solids_potted
            elif player_group == PlayerGroup.STRIPES:
                return 7 - stripes_potted
            return "-"

        hud_color = (255, 255, 255)
        p0_text = f"Player 1 ({player0_group.name}): {remaining(player0_group)} left"
        p1_text = f"Player 2 ({player1_group.name}): {remaining(player1_group)} left"

        p0_surf = font.render(p0_text, True, hud_color)
        p1_surf = font.render(p1_text, True, hud_color)

        screen.blit(p0_surf, (60, 20))
        screen.blit(p1_surf, (1250, 20))

        # Optionally highlight current player
        current_color = (255, 200, 0)
        turn_text = font.render(
            f"Current Player: {state.current_player + 1}", True, current_color)
        screen.blit(turn_text, (720, 40))

        pygame.display.flip()

    pygame.quit()
    sys.exit()
