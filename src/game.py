from __future__ import annotations

import math
from typing import List, Tuple

import pygame

from constants import (
    ACHIEVEMENT_DISPLAY_TIME,
    FPS,
    MAX_POWER,
    MIN_POWER,
    MIN_SPEED,
    POWER_INCREMENT,
    SPIN_SIDE_SCALE,
    SPIN_TB_SCALE,
    SPIN_WIDGET_CENTER,
    SPIN_WIDGET_RADIUS,
    TABLE_BOTTOM,
    TABLE_LEFT,
    TABLE_RIGHT,
    TABLE_TOP,
    WINDOW_SIZE,
)
from entities import Table
from physics import (
    apply_table_friction,
    create_standard_pockets,
    handle_ball_collisions,
    handle_table_collisions,
    integrate_orientation,
    is_ball_potted,
    reset_cue_ball,
    update_position,
)
from rules import (
    BallGroup,
    ShotLog,
    all_balls_stopped,
    create_eightball_state,
    register_first_hit,
    resolve_shot,
)
from sound_manager import SoundManager
from textures import generate_ball_textures
from ui import (
    BallSphereRenderer,
    SpinWidget,
    draw_achievement,
    draw_ball_sphere,
    draw_cue_stick,
    draw_info_button,
    draw_info_panel,
    draw_power_indicator,
    draw_potted_message,
    draw_spin_widget,
    draw_table,
)


class GameApp:
    def __init__(self) -> None:
        pygame.init()
        pygame.font.init()

        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption("Billiard Game")

        self.clock = pygame.time.Clock()
        self.running = True

        self.table = Table(TABLE_LEFT, TABLE_RIGHT, TABLE_TOP, TABLE_BOTTOM)
        self.pockets = create_standard_pockets(self.table)

        self.state = create_eightball_state(self.table)
        self.cue_ball = self.state.balls[0].ball

        # Textures + renderer
        self.ball_textures = generate_ball_textures(w=640, h=320)
        self.renderer = BallSphereRenderer(radius=self.cue_ball.radius, supersample=2)

        # UI
        self.font = pygame.font.SysFont(None, 28)
        self.small_font = pygame.font.SysFont(None, 22)

        self.info_button_rect = pygame.Rect(WINDOW_SIZE[0] - 150, WINDOW_SIZE[1] - 52, 130, 36)
        self.show_info = False

        self.spin_widget = SpinWidget(center=SPIN_WIDGET_CENTER, radius=SPIN_WIDGET_RADIUS)

        # Shot state
        self.aiming_angle = 0.0
        self.shot_power = MIN_POWER
        self.shot_in_progress = False

        # Messages
        self.total_time = 0.0
        self.last_potted_time: float | None = None
        self.last_potted_text: str | None = None

        # Sounds
        self.sound_manager = SoundManager()
        self.last_ball_hit_time = 0.0
        self.last_rail_hit_time = 0.0
        self.ball_hit_cooldown = 0.045
        self.rail_hit_cooldown = 0.060

        # Achievements
        self.achievement_display_start: float | None = None
        self.achievement_display_progress = 0.0
        self.achievement_just_unlocked = False

    # -------------------- Main loop --------------------

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.total_time += dt

            self._handle_events()
            self._update_physics(dt)
            self._update_achievements_state()
            self._render_frame()

        pygame.quit()

    # -------------------- Events -----------------------

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    self.sound_manager.toggle_mute()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._handle_mousebuttondown(event)

            elif event.type == pygame.MOUSEBUTTONUP:
                self._handle_mousebuttonup(event)

            elif event.type == pygame.MOUSEMOTION:
                self._handle_mousemotion(event)

            elif event.type == pygame.MOUSEWHEEL:
                self._handle_mousewheel(event)

    def _handle_mousebuttondown(self, event: pygame.event.Event) -> None:
        if event.button != 1:
            return

        # Info button
        if self.info_button_rect.collidepoint(event.pos):
            self.show_info = not self.show_info
            return

        # Spin widget dragging (only when balls are stopped)
        if not self.shot_in_progress and all_balls_stopped(self.state, MIN_SPEED):
            if self.spin_widget.hit_test(event.pos):
                self.spin_widget.dragging = True
                self.spin_widget.set_from_mouse(event.pos)
                return

    def _handle_mousebuttonup(self, event: pygame.event.Event) -> None:
        if event.button != 1:
            return

        # End spin drag
        if self.spin_widget.dragging:
            self.spin_widget.dragging = False
            return

        # Never shoot by releasing on UI elements
        if self.info_button_rect.collidepoint(event.pos):
            return
        if self.spin_widget.hit_test(event.pos):
            return

        # Do not shoot if game over or shot already in progress
        if self.state.game_over or self.shot_in_progress:
            return

        # Only allow shooting when all balls are stopped
        if not all_balls_stopped(self.state, MIN_SPEED):
            return

        # Cue ball must be still
        if self.cue_ball.vx != 0.0 or self.cue_ball.vy != 0.0:
            return

        # Apply shot velocity
        vx = math.cos(self.aiming_angle) * self.shot_power
        vy = math.sin(self.aiming_angle) * self.shot_power
        self.cue_ball.set_velocity(vx, vy)

        # Apply spin according to selector (8 Ball Pool style)
        self._apply_selected_spin_to_cue_ball(vx, vy)

        self.shot_in_progress = True
        self.state.shot_log = ShotLog()

        # Sound
        power_factor = min(self.shot_power / MAX_POWER, 1.0)
        self.sound_manager.play_cue_hit(power_factor)

        # Reset selector and power for next shot
        self.spin_widget.reset()
        self.shot_power = MIN_POWER

    def _handle_mousemotion(self, event: pygame.event.Event) -> None:
        # Spin drag
        if self.spin_widget.dragging:
            self.spin_widget.set_from_mouse(event.pos)
            return

        # Aim update only when balls are stopped and cue is still
        if self.shot_in_progress:
            return
        if not all_balls_stopped(self.state, MIN_SPEED):
            return
        if self.cue_ball.vx != 0.0 or self.cue_ball.vy != 0.0:
            return

        mx, my = event.pos
        dx = mx - self.cue_ball.x
        dy = my - self.cue_ball.y
        self.aiming_angle = math.atan2(dy, dx)

    def _handle_mousewheel(self, event: pygame.event.Event) -> None:
        if self.shot_in_progress:
            return
        if not all_balls_stopped(self.state, MIN_SPEED):
            return
        if self.cue_ball.vx != 0.0 or self.cue_ball.vy != 0.0:
            return

        if event.y > 0:
            self.shot_power = min(self.shot_power + POWER_INCREMENT, MAX_POWER)
        elif event.y < 0:
            self.shot_power = max(self.shot_power - POWER_INCREMENT, MIN_POWER)

    def _apply_selected_spin_to_cue_ball(self, vx: float, vy: float) -> None:
        sx, sy = self.spin_widget.offset  # normalized
        speed = math.hypot(vx, vy)
        if speed <= 1e-9:
            return

        # Shot direction and perpendicular
        ux, uy = vx / speed, vy / speed
        tx, ty = -uy, ux

        R = float(self.cue_ball.radius)

        # Top/back spin is an in-plane angular velocity along t
        omega_tb = (-sy) * (speed / R) * SPIN_TB_SCALE
        self.cue_ball.omega_x += omega_tb * tx
        self.cue_ball.omega_y += omega_tb * ty

        # Side spin is ω about the vertical axis
        self.cue_ball.omega_z += (sx) * (speed / R) * SPIN_SIDE_SCALE

    # -------------------- Physics ----------------------

    def _update_physics(self, dt: float) -> None:
        if not self.shot_in_progress:
            return

        # Update each ball
        for info in self.state.balls.values():
            if info.pocketed:
                continue

            ball = info.ball
            old_vx, old_vy = ball.vx, ball.vy

            update_position(ball, dt)
            apply_table_friction(ball, dt)
            integrate_orientation(ball, dt)
            handle_table_collisions(ball, self.table, self.pockets)

            # Rail sound if velocity changed significantly
            if (old_vx != ball.vx or old_vy != ball.vy) and (self.total_time - self.last_rail_hit_time > self.rail_hit_cooldown):
                impact = math.hypot(old_vx - ball.vx, old_vy - ball.vy)
                if impact > 120.0:
                    self.sound_manager.play_rail_hit(min(impact / 1400.0, 1.0))
                    self.last_rail_hit_time = self.total_time

            # Pocketing
            if is_ball_potted(ball, self.pockets):
                info.pocketed = True
                self.state.shot_log.pocketed.append(info.number)
                if info.group is BallGroup.CUE:
                    self.state.shot_log.scratch = True
                self.sound_manager.play_pocket()

        # Ball-ball collisions
        active_balls = [info.ball for info in self.state.balls.values() if not info.pocketed]
        handle_ball_collisions(active_balls, on_collision=self._on_ball_collision)

        # End-of-shot
        self._check_end_of_shot()

    def _on_ball_collision(self, a, b) -> None:
        register_first_hit(self.state, a, b)

        if self.total_time - self.last_ball_hit_time <= self.ball_hit_cooldown:
            return

        rel = math.hypot(a.vx - b.vx, a.vy - b.vy)
        if rel < 90.0:
            return

        self.sound_manager.play_ball_hit(min(rel / 1200.0, 1.0))
        self.last_ball_hit_time = self.total_time

    def _check_end_of_shot(self) -> None:
        if not all_balls_stopped(self.state, MIN_SPEED):
            return

        # Hard stop small residuals
        for info in self.state.balls.values():
            if info.pocketed:
                continue
            ball = info.ball
            if ball.vx * ball.vx + ball.vy * ball.vy <= MIN_SPEED * MIN_SPEED:
                ball.vx = 0.0
                ball.vy = 0.0
                # Let spin decay quickly once stopped
                ball.omega_x *= 0.2
                ball.omega_y *= 0.2
                ball.omega_z *= 0.2

        self.shot_in_progress = False

        old_player = self.state.current_player
        self.last_potted_time = None
        self.last_potted_text = None

        resolve_shot(self.state)

        if self.state.current_player != old_player:
            self.achievement_just_unlocked = False

        if self.state.shot_log.pocketed:
            self.last_potted_time = self.total_time
            if 8 in self.state.shot_log.pocketed and self.state.game_over and self.state.winner is not None:
                self.last_potted_text = f"BLACK BALL POTTED – PLAYER {self.state.winner + 1} WON"
            elif self.state.shot_log.scratch:
                self.last_potted_text = "Cue ball potted – ball in hand (simplified)"

        # If cue ball pocketed: reset to a legal spot (simplified)
        if self.state.shot_log.scratch:
            cue_info = self.state.balls[0]
            cue_info.pocketed = False
            reset_cue_ball(cue_info.ball, self.table)

        self.cue_ball = self.state.balls[0].ball
        self.state.shot_log = ShotLog()

    # -------------------- Achievements -----------------

    def _update_achievements_state(self) -> None:
        if not self.state.achievements:
            return

        ach = self.state.achievements[0]

        if (
            ach.unlocked_by is not None
            and ach.unlocked_time is None
            and not self.achievement_just_unlocked
        ):
            ach.unlocked_time = self.total_time
            self.achievement_display_start = self.total_time
            self.achievement_display_progress = 0.0
            self.achievement_just_unlocked = True
            self.sound_manager.play_achievement()

        if self.achievement_display_start is None:
            return

        elapsed = self.total_time - self.achievement_display_start
        self.achievement_display_progress = min(elapsed / 0.5, 1.0)

        if elapsed > ACHIEVEMENT_DISPLAY_TIME:
            self.achievement_display_start = None
            self.achievement_display_progress = 0.0

    # -------------------- Rendering --------------------

    def _render_frame(self) -> None:
        draw_table(self.screen, self.table, self.pockets)

        # Balls
        for num, info in self.state.balls.items():
            if info.pocketed:
                continue
            tex = self.ball_textures[0 if num == 0 else num]
            draw_ball_sphere(self.screen, info.ball, tex, self.renderer)

        # Cue + power
        if not self.state.game_over and not self.shot_in_progress and all_balls_stopped(self.state, MIN_SPEED):
            draw_cue_stick(self.screen, self.cue_ball, self.aiming_angle, self.shot_power, MAX_POWER)
            draw_power_indicator(self.screen, self.small_font, self.shot_power, MIN_POWER, MAX_POWER)

        # Right-side spin selector
        draw_spin_widget(self.screen, self.spin_widget, self.small_font)

        # Messages
        if self.last_potted_text and self.last_potted_time is not None:
            if self.total_time - self.last_potted_time < 2.5:
                draw_potted_message(self.screen, self.small_font, self.last_potted_text)

        # Info button/panel
        draw_info_button(self.screen, self.small_font, self.info_button_rect, self.show_info)
        if self.show_info:
            draw_info_panel(self.screen, self.small_font)

        # Turn indicator (simple)
        self._draw_turn_text()

        # Achievement
        self._render_achievement_overlay()

        pygame.display.flip()

    def _draw_turn_text(self) -> None:
        if self.state.game_over and self.state.winner is not None:
            msg = f"GAME OVER – PLAYER {self.state.winner + 1} WINS"
        else:
            msg = f"PLAYER {self.state.current_player + 1} TO SHOOT"

        surf = self.font.render(msg, True, (245, 245, 245))
        self.screen.blit(surf, (TABLE_LEFT, 18))

    def _render_achievement_overlay(self) -> None:
        if not self.state.achievements:
            return
        if self.achievement_display_start is None:
            return

        ach = self.state.achievements[0]
        if ach.unlocked_by is None:
            return

        draw_achievement(
            self.screen,
            self.font,
            ach.unlocked_by,
            ach.name,
            ach.description,
            self.achievement_display_progress,
        )


def run() -> None:
    GameApp().run()
