import sys
from typing import Dict, List, Optional, Tuple, Union

import math
import pygame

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
    ACHIEVEMENT_DISPLAY_TIME,
    BACKGROUND_COLOR,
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
    draw_achievement,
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


def _load_image_or_exit(path: str, *, alpha: bool) -> pygame.Surface:
    """Load an image or terminate the program with an error message."""
    try:
        if alpha:
            surf = pygame.image.load(path).convert_alpha()
        else:
            surf = pygame.image.load(path).convert()
    except pygame.error as exc:
        print(f"Could not load image '{path}': {exc}")
        pygame.quit()
        sys.exit(1)
    return surf


# ----------------------------------------------------------------------
# Themes
# ----------------------------------------------------------------------

THEMES: Dict[str, Dict[str, str]] = {
    "BOTAY": {
        # current paths from constants (your current look)
        "table": TABLE_IMAGE_PATH,
        "cue": CUE_IMAGE_PATH,
        "cueball": CUEBALL_IMAGE_PATH,
        "stripe_ball": STRIPE_BALL_PATH,
        "solid_ball": SOLID_BALL_PATH,
        "eight_ball": EIGHT_BALL_PATH,
    },
    "Christmas": {
        # replace with your actual Christmas asset paths
        "table": "assets/christmas_table.png",
        "cue": "assets/christmas_cue.png",
        "cueball": "assets/cueball.png",
        "stripe_ball": "assets/christmas_stripes_ball.png",
        "solid_ball": "assets/christmas_solid_ball.png",
        "eight_ball": "assets/flat_eight_ball.png",
    },
}


def choose_theme(screen: pygame.Surface, clock: pygame.time.Clock) -> Dict[str, str]:
    """Simple start screen where the player chooses a theme."""
    font_title = pygame.font.SysFont(None, 72)
    font_btn = pygame.font.SysFont(None, 40)

    theme_names = ["BOTAY", "Christmas"]
    selected_idx = 0

    while True:
        # Layout for buttons
        btn_width, btn_height = 320, 70
        spacing = 30
        total_h = 2 * btn_height + spacing

        center_x = WINDOW_SIZE[0] // 2
        start_y = WINDOW_SIZE[1] // 2 - total_h // 2

        botay_rect = pygame.Rect(0, 0, btn_width, btn_height)
        botay_rect.center = (center_x, start_y + btn_height // 2)

        xmas_rect = pygame.Rect(0, 0, btn_width, btn_height)
        xmas_rect.center = (
            center_x,
            start_y + btn_height + spacing + btn_height // 2,
        )

        # --- events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)

            if event.type == pygame.KEYDOWN:
                # Keyboard selection
                if event.key in (pygame.K_UP, pygame.K_w):
                    selected_idx = (selected_idx - 1) % len(theme_names)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected_idx = (selected_idx + 1) % len(theme_names)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return THEMES[theme_names[selected_idx]]
                elif event.key == pygame.K_1:
                    return THEMES["BOTAY"]
                elif event.key == pygame.K_2:
                    return THEMES["Christmas"]

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if botay_rect.collidepoint(event.pos):
                    return THEMES["BOTAY"]
                if xmas_rect.collidepoint(event.pos):
                    return THEMES["Christmas"]

        # --- drawing ---
        screen.fill(BACKGROUND_COLOR)

        title_surf = font_title.render("Choose Theme", True, (255, 255, 255))
        title_rect = title_surf.get_rect(
            center=(WINDOW_SIZE[0] // 2, WINDOW_SIZE[1] // 3)
        )
        screen.blit(title_surf, title_rect)

        # draw buttons with highlight
        for idx, (name, rect) in enumerate(
            [("BOTAY", botay_rect), ("Christmas", xmas_rect)]
        ):
            if idx == selected_idx:
                color = (220, 200, 60)
                border = 4
            else:
                color = (80, 80, 80)
                border = 2

            pygame.draw.rect(screen, color, rect, border)

            label = font_btn.render(name, True, (255, 255, 255))
            label_rect = label.get_rect(center=rect.center)
            screen.blit(label, label_rect)

        hint = font_btn.render(
            "Enter or 1/2, to choose the theme",
            True,
            (200, 200, 200),
        )
        hint_rect = hint.get_rect(
            center=(WINDOW_SIZE[0] // 2, WINDOW_SIZE[1] - 80)
        )
        screen.blit(hint, hint_rect)

        pygame.display.flip()
        clock.tick(FPS)


class GameApp:
    """High-level controller for the billiard game."""

    def __init__(self) -> None:
        # Pygame and mixer initialization
        pygame.init()
        pygame.mixer.quit()

        # Sound settings
        pygame.mixer.pre_init(
            frequency=44100,
            size=-16,
            channels=2,
            buffer=1024,
        )
        pygame.mixer.init()

        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption("Billiard Game – rails & jaws")
        self.clock = pygame.time.Clock()
        self.sound_manager = SoundManager()

        # --- choose theme on the start screen ---
        self.theme_paths: Dict[str, str] = choose_theme(
            self.screen, self.clock)

        # Images and fonts
        (
            self.table_image,
            self.cue_image,
            self.cueball_image,
            self.ball_images,
            self.font,
            self.coord_font,
        ) = self._load_images_and_fonts()

        # Info button in the bottom-left corner
        self.info_button_rect = pygame.Rect(20, WINDOW_SIZE[1] - 60, 90, 30)
        self.show_info = False

        # Table geometry and physical objects
        self.table = Table(
            left=TABLE_LEFT,
            right=TABLE_RIGHT,
            top=TABLE_TOP,
            bottom=TABLE_BOTTOM,
        )

        # Full 8-ball state: cue ball + rack
        self.state: EightBallState = create_eightball_state(self.table)
        print(
            f"DEBUG: Achievement state on game start: {self.state.achievements[0]}")
        self.cue_ball: Ball = self.state.balls[0].ball

        self.pockets = create_standard_pockets(self.table, POCKET_RADIUS)
        self.rail_segments: List[RailSegment] = self._create_rail_segments()

        # Aiming state
        self.aiming_angle: float = 0.0  # Angle in radians
        self.shot_power: float = MIN_POWER  # Initial shot power

        # Messages about potted balls
        self.last_potted_time: Optional[float] = None
        self.last_potted_text: Optional[str] = None
        self.pot_message_duration: float = 1.0

        # Sound parameters (cooldowns for wall / ball collisions)
        self.ball_hit_cooldown: float = 0.02
        self.collision_cooldown: float = 0.05

        # Initialise times so that the very first collision is NOT suppressed
        self.last_collision_time: float = -self.collision_cooldown
        self.last_ball_hit_time: float = -self.ball_hit_cooldown

        # Points where you right-clicked (for calibration)
        self.calibration_points: List[Tuple[int, int]] = []

        self.running: bool = True
        self.total_time: float = 0.0
        self.shot_in_progress: bool = False

        # Achievements
        self.achievement_display_start: Optional[float] = None
        self.achievement_display_progress: float = 0.0
        self.achievement_just_unlocked: bool = False

    # ---------------------- Setup helpers -----------------------------

    def _load_images_and_fonts(
        self,
    ) -> Tuple[
        pygame.Surface,
        pygame.Surface,
        pygame.Surface,
        Dict[int, pygame.Surface],
        pygame.font.Font,
        pygame.font.Font,
    ]:
        """Load all images and fonts used by the game."""
        # Table image
        table_raw = _load_image_or_exit(self.theme_paths["table"], alpha=False)
        table_image = pygame.transform.smoothscale(table_raw, WINDOW_SIZE)

        # Cue image
        cue_raw = _load_image_or_exit(self.theme_paths["cue"], alpha=True)
        cue_image = pygame.transform.smoothscale(cue_raw, (650, 150))

        # Cue ball sprite
        cueball_raw = _load_image_or_exit(
            self.theme_paths["cueball"], alpha=True)
        cueball_image = pygame.transform.smoothscale(
            cueball_raw,
            (BALL_RADIUS * 2, BALL_RADIUS * 2),
        )

        # Object balls 1–15
        ball_images: Dict[int, pygame.Surface] = {}
        for number in range(1, 16):
            if number == 8:
                path = self.theme_paths["eight_ball"]
            elif number < 8:
                path = self.theme_paths["stripe_ball"]
            else:
                path = self.theme_paths["solid_ball"]

            raw = _load_image_or_exit(path, alpha=True)
            image = pygame.transform.smoothscale(
                raw,
                (BALL_RADIUS * 2, BALL_RADIUS * 2),
            )
            ball_images[number] = image

        font = pygame.font.SysFont(None, 28)
        coord_font = pygame.font.SysFont(None, 22)  # for mouse coordinates

        return table_image, cue_image, cueball_image, ball_images, font, coord_font

    def _create_rail_segments(self) -> List[RailSegment]:
        """Create all custom rail segments (jaws) for the pockets."""
        return [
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

    # ------------------------ Main loop -------------------------------

    def run(self) -> None:
        """Main game loop."""
        while self.running:
            dt_ms = self.clock.tick(FPS)
            dt = dt_ms / 1000.0
            self.total_time += dt

            # Update internal state for achievements
            self._update_achievements_state()

            # EVENT HANDLING
            self._handle_events()

            # PHYSICS UPDATE
            self._update_physics(dt)

            # RENDER
            self._render_frame()

        pygame.quit()
        sys.exit()

    # ---------------------- Event handling ----------------------------

    def _handle_events(self) -> None:
        """Process all pending Pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._handle_mousebuttondown(event)
            elif event.type == pygame.MOUSEBUTTONUP:
                self._handle_mousebuttonup(event)
            elif event.type == pygame.MOUSEMOTION:
                self._handle_mousemotion(event)
            elif event.type == pygame.MOUSEWHEEL:
                self._handle_mousewheel(event)

    def _handle_keydown(self, event: pygame.event.Event) -> None:
        """Handle key presses (mute toggle, etc.)."""
        if event.key == pygame.K_m:
            is_muted = self.sound_manager.toggle_mute()
            print(f"Sound {'muted' if is_muted else 'unmuted'}")

    def _handle_mousebuttondown(self, event: pygame.event.Event) -> None:
        """Handle mouse button presses."""
        # LEFT CLICK: toggle info button
        if event.button == 1 and self.info_button_rect.collidepoint(event.pos):
            self.show_info = not self.show_info
            return

        # RIGHT CLICK: calibration point
        if event.button == 3:
            x, y = event.pos
            self.calibration_points.append((x, y))
            print(f"CALIBRATION CLICK at (x={x}, y={y})")

    def _handle_mousebuttonup(self, event: pygame.event.Event) -> None:
        """Handle mouse button releases (shooting)."""
        # LEFT CLICK: aiming / shooting
        if event.button != 1:
            return

        # Do not shoot if we released on the info button
        if self.info_button_rect.collidepoint(event.pos):
            return

        # Do not shoot if the game is already over
        if self.state.game_over:
            return

        # Do not shoot if a shot is already in progress
        if self.shot_in_progress:
            return

        # Start a new shot only if the cue ball is at rest
        if (self.cue_ball.vx, self.cue_ball.vy) != (0.0, 0.0):
            return

        # Compute shot velocity from angle and current power
        vx = math.cos(self.aiming_angle) * self.shot_power
        vy = math.sin(self.aiming_angle) * self.shot_power
        self.cue_ball.set_velocity(vx, vy)

        self.shot_in_progress = True
        self.state.shot_log = ShotLog()

        # Play cue hit sound immediately
        # Compute hit strength based on distance from ball to mouse
        mouse_x, mouse_y = pygame.mouse.get_pos()
        dx = mouse_x - self.cue_ball.x
        dy = mouse_y - self.cue_ball.y
        distance = (dx * dx + dy * dy) ** 0.5
        # Normalize power factor to [0, 1]
        power_factor = min(distance / 300.0, 1.0)
        self.sound_manager.play_cue_hit(power_factor)

        # Reset power for the next shot
        self.shot_power = MIN_POWER

    def _handle_mousemotion(self, event: pygame.event.Event) -> None:
        """Update aiming angle while cue ball is at rest."""
        if (self.cue_ball.vx, self.cue_ball.vy) != (0.0, 0.0):
            return

        mouse_x, mouse_y = event.pos
        dx = mouse_x - self.cue_ball.x
        dy = mouse_y - self.cue_ball.y
        self.aiming_angle = math.atan2(dy, dx)

    def _handle_mousewheel(self, event: pygame.event.Event) -> None:
        """Adjust shot power with mouse wheel while the cue ball is at rest."""
        if (self.cue_ball.vx, self.cue_ball.vy) != (0.0, 0.0):
            return

        # Regulating the shot power
        if event.y > 0:  # Scroll up for bigger shot power
            self.shot_power = min(self.shot_power + POWER_INCREMENT, MAX_POWER)
        elif event.y < 0:  # Scroll down for smaller shot power
            self.shot_power = max(self.shot_power - POWER_INCREMENT, MIN_POWER)

    # ------------------------- Physics --------------------------------

    def _update_physics(self, dt: float) -> None:
        """Advance simulation for all balls if a shot is in progress."""
        if not self.shot_in_progress:
            return

        # Update all non-pocketed balls
        self._update_ball_positions(dt)

        # Ball–ball collisions, with callback for first hit
        self._handle_ball_collisions()

        # Check end of shot and apply rules
        self._check_end_of_shot()

    def _update_ball_positions(self, dt: float) -> None:
        """Move balls, apply friction, walls, rails, potting, and sounds."""
        for info in self.state.balls.values():
            if info.pocketed:
                continue

            ball = info.ball
            old_vx, old_vy = ball.vx, ball.vy

            update_position(ball, dt)
            apply_friction(ball, FRICTION_COEFF, dt, MIN_SPEED)
            handle_wall_collision(ball, self.table)
            handle_segment_collisions(ball, self.rail_segments)

            # Check collision with rail for each ball
            if (
                (old_vx != ball.vx or old_vy != ball.vy)
                and self.total_time - self.last_collision_time > self.collision_cooldown
            ):
                # Compute impact speed
                impact_speed = math.hypot(old_vx - ball.vx, old_vy - ball.vy)
                # Minimum impact speed to trigger sound
                if impact_speed > 50.0:
                    self.sound_manager.play_rail_hit(impact_speed / 1000.0)
                    self.last_collision_time = self.total_time

            # Check whether the ball is potted
            if is_ball_potted(ball, self.pockets):
                info.pocketed = True
                self.state.shot_log.pocketed.append(info.number)
                if info.group is BallGroup.CUE:
                    self.state.shot_log.scratch = True
                # Play pocket sound for each potted ball
                self.sound_manager.play_pocket()

    def _handle_ball_collisions(self) -> None:
        """Handle ball–ball collisions with callback for first hit and sound."""
        active_balls = [
            info.ball for info in self.state.balls.values()
            if not info.pocketed
        ]

        handle_ball_collisions(
            active_balls,
            on_collision=self._on_ball_collision,
        )

    def _on_ball_collision(self, a: Ball, b: Ball) -> None:
        """Callback to process ball–ball collisions."""
        # Register first hit for the rules engine
        register_first_hit(self.state, a, b)

        # Global cooldown so we do not spam sounds
        if self.total_time - self.last_ball_hit_time <= self.ball_hit_cooldown:
            return

        # Compute relative velocity to determine volume
        rel_velocity = math.hypot(a.vx - b.vx, a.vy - b.vy)
        # Ignore ultra-soft taps
        MIN_BALL_HIT_SPEED = 60.0
        if rel_velocity < MIN_BALL_HIT_SPEED:
            return

        # Normalize volume (maximum around speed 1000 pixels / second)
        volume_factor = min(rel_velocity / 1000.0, 1.0)
        if volume_factor < 0.2:
            volume_factor = 0.2

        self.sound_manager.play_ball_hit(volume_factor)
        self.last_ball_hit_time = self.total_time

    def _check_end_of_shot(self) -> None:
        """Determine if all balls stopped and apply rule resolution."""
        if not all_balls_stopped(self.state, MIN_SPEED):
            return

        for info in self.state.balls.values():
            if info.pocketed:
                continue
            if info.ball.vx**2 + info.ball.vy**2 <= MIN_SPEED**2:
                info.ball.vx = 0.0
                info.ball.vy = 0.0

        self.shot_in_progress = False

        old_player = self.state.current_player

        # Reset last message by default
        self.last_potted_time = None
        self.last_potted_text = None

        # Apply rules (may set game_over and winner)
        resolve_shot(self.state)

        if self.state.current_player != old_player:
            self.achievement_just_unlocked = False

        if self.state.shot_log.pocketed:
            self.last_potted_time = self.total_time

            # 8-ball potted and game decided
            if (
                8 in self.state.shot_log.pocketed
                and self.state.game_over
                and self.state.winner is not None
            ):
                self.last_potted_text = (
                    f"BLACK BALL POTTED – PLAYER {self.state.winner + 1} WON"
                )
            # Otherwise, just a scratch message
            elif self.state.shot_log.scratch:
                self.last_potted_text = "Cue ball potted – reset to center"

        # Cue ball may have been reset; refresh shortcut
        self.cue_ball = self.state.balls[0].ball

        # Clear log for next shot
        self.state.shot_log = ShotLog()

    # ---------------------- Achievements ------------------------------

    def _update_achievements_state(self) -> None:
        """Update internal timers and state for achievements."""
        if not self.state.achievements:
            return

        three_in_a_row_achievement = self.state.achievements[0]

        # Achievement unlocked just now
        if (
            three_in_a_row_achievement.unlocked_by is not None
            and three_in_a_row_achievement.unlocked_time is None
            and not self.achievement_just_unlocked
        ):
            # Achievement unlocked
            three_in_a_row_achievement.unlocked_time = self.total_time
            self.achievement_display_start = self.total_time
            self.achievement_display_progress = 0.0
            self.achievement_just_unlocked = True
            self.sound_manager.play_achievement()  # Playing achievement sound

        if self.achievement_display_start is None:
            return

        elapsed = self.total_time - self.achievement_display_start
        self.achievement_display_progress = min(elapsed / 0.5, 1.0)

        if elapsed > ACHIEVEMENT_DISPLAY_TIME:
            self.achievement_display_start = None
            self.achievement_display_progress = 0.0

    # ----------------------- Rendering --------------------------------

    def _render_frame(self) -> None:
        """Draw one full frame to the screen."""
        draw_table(self.screen, self.table_image)

        # DEBUG OVERLAYS
        if DEBUG_OVERLAYS:
            draw_playfield_debug(self.screen, self.table)
            draw_pockets_debug(self.screen, self.pockets)
            draw_rail_segments_debug(self.screen, self.rail_segments)

        # Draw all balls
        self._render_balls()

        # Draw cue and power bar only when not moving
        self._render_cue_and_power()

        # Potted ball message
        self._render_potted_message()

        # Info button + optional info panel
        self._render_info_panel()

        # Debug overlays (mouse coords and calibration points)
        self._render_debug_overlays()

        # Achievement display
        self._render_achievements()

        # HUD: show potted ball counts for each player
        self._render_hud()

        pygame.display.flip()

    def _render_balls(self) -> None:
        """Draw cue ball and all non-pocketed object balls."""
        for info in self.state.balls.values():
            if info.pocketed:
                continue

            if info.number == 0:
                # Cue ball uses its own sprite
                draw_ball(self.screen, info.ball, self.cueball_image)
            else:
                # Object balls 1–15 use individual sprites from assets
                image = self.ball_images.get(info.number)
                if image is not None:
                    draw_object_ball(self.screen, info.ball, image)

    def _render_cue_and_power(self) -> None:
        """Draw cue and power indicator when no balls are moving."""
        if self.shot_in_progress:
            return
        if (self.cue_ball.vx, self.cue_ball.vy) != (0.0, 0.0):
            return

        draw_cue(
            self.screen,
            self.cue_image,
            self.cue_ball,
            self.aiming_angle,
            self.shot_power,
            MAX_POWER,
        )
        draw_power_indicator(
            self.screen,
            self.font,
            self.shot_power,
            MIN_POWER,
            MAX_POWER,
        )

    def _render_potted_message(self) -> None:
        """Show last potted message for a short time, or permanently if game over."""
        if self.last_potted_time is None or self.last_potted_text is None:
            return

        # If the game is over, keep the message; otherwise, hide after a delay
        if self.state.game_over:
            draw_potted_message(
                self.screen,
                self.font,
                self.last_potted_text,
            )
            return

        if self.total_time - self.last_potted_time < self.pot_message_duration:
            draw_potted_message(
                self.screen,
                self.font,
                self.last_potted_text,
            )
        else:
            self.last_potted_time = None
            self.last_potted_text = None

    def _render_info_panel(self) -> None:
        """Draw info button and, if open, the info panel with rules."""
        draw_info_button(
            self.screen,
            self.font,
            self.info_button_rect,
            self.show_info,
        )
        if self.show_info:
            draw_info_panel(self.screen, self.font)

    def _render_debug_overlays(self) -> None:
        """Draw mouse coordinates and calibration points."""
        # Draw mouse coordinates overlay
        if SHOW_CURSOR:
            draw_mouse_coords(self.screen, self.coord_font)
        # Draw calibration points
        if self.calibration_points:
            draw_calibration_points(self.screen, self.calibration_points)

    def _render_achievements(self) -> None:
        """Draw achievement banner if any achievement is being shown."""
        if (
            self.achievement_display_start is None
            or not self.state.achievements
        ):
            return

        three_in_a_row_achievement = self.state.achievements[0]
        if three_in_a_row_achievement.unlocked_by is None:
            return

        elapsed = self.total_time - self.achievement_display_start
        if elapsed > ACHIEVEMENT_DISPLAY_TIME - 0.5:
            hide_progress = (
                elapsed - (ACHIEVEMENT_DISPLAY_TIME - 0.5)
            ) / 0.5
            display_progress = 1.0 - hide_progress
        else:
            display_progress = self.achievement_display_progress

        draw_achievement(
            self.screen,
            self.font,
            three_in_a_row_achievement.unlocked_by,
            three_in_a_row_achievement.name,
            three_in_a_row_achievement.description,
            display_progress,
        )

    def _render_hud(self) -> None:
        """Show how many balls each player has left and whose turn it is."""
        # --- HUD: show potted ball counts for each player ---
        solids_potted = sum(
            1 for i in range(1, 8)
            if self.state.balls[i].pocketed
        )
        stripes_potted = sum(
            1 for i in range(9, 16)
            if self.state.balls[i].pocketed
        )

        # Note: player_groups[1] is Player 1, [0] is Player 2 (kept as in original)
        player0_group = self.state.player_groups[1]
        player1_group = self.state.player_groups[0]

        # Count remaining balls for each player (only after groups assigned)
        def remaining(player_group: PlayerGroup) -> Union[int, str]:
            if player_group == PlayerGroup.SOLIDS:
                return 7 - solids_potted
            if player_group == PlayerGroup.STRIPES:
                return 7 - stripes_potted
            return "-"

        hud_color = (255, 255, 255)
        p0_text = f"Player 1 -- {player0_group.name}"
        p1_text = f"Player 2 -- {player1_group.name}"

        p0_surf = self.font.render(p0_text, True, hud_color)
        p1_surf = self.font.render(p1_text, True, hud_color)

        self.screen.blit(p0_surf, (60, 20))
        self.screen.blit(p1_surf, (1250, 20))

        # Optionally highlight current player
        current_color = (255, 200, 0)
        turn_text = self.font.render(
            f"Current Player: {self.state.current_player + 1}",
            True,
            current_color,
        )
        self.screen.blit(turn_text, (720, 40))


def run() -> None:
    """Entry point used by main.py to start the game."""
    app = GameApp()
    app.run()
