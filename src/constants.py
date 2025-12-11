from typing import Final, Tuple, Dict


# Window
WINDOW_SIZE: Final[Tuple[int, int]] = (1600, 1000)

# Table
TABLE_LEFT: Final[int] = 172
TABLE_RIGHT: Final[int] = 1428
TABLE_TOP: Final[int] = 156
TABLE_BOTTOM: Final[int] = 839

# Basic colors
BACKGROUND_COLOR: Final[Tuple[int, int, int]] = (0, 0, 0)

# UI and overlays colors
UI_TEXT_COLOR: Final[Tuple[int, int, int]] = (255, 255, 255)
UI_BG_COLOR: Final[Tuple[int, int, int]] = (0, 0, 0)

DEBUG_TABLE_RECT_COLOR: Final[Tuple[int, int, int]] = (255, 0, 0)
DEBUG_SEGMENT_COLOR: Final[Tuple[int, int, int]] = (255, 0, 255)
DEBUG_POCKET_COLOR: Final[Tuple[int, int, int]] = (0, 0, 0)
AIM_LINE_COLOR: Final[Tuple[int, int, int]] = (255, 255, 0)

# Ball
BALL_RADIUS: Final[int] = 27
# Friction and timing parameters
FRICTION_COEFF: Final[float] = 0.5
MIN_SPEED: Final[float] = 25.0

POWER_SCALE: Final[float] = 3.5
FPS: Final[int] = 60

# Paths
TABLE_IMAGE_PATH: Final[str] = "assets/frozen_table.png"
CUEBALL_IMAGE_PATH: Final[str] = "assets/blood_cueball.png"

# Pocket radius
POCKET_RADIUS: Final[float] = BALL_RADIUS * 1.6

# Overlays that show the true hitboxes of the rails and pockets
DEBUG_OVERLAYS: Final[bool] = False

# Shows the current coordinates of the cursor
SHOW_CURSOR: Final[bool] = False

# Rail damping: fraction of speed lost on the normal component at each bounce
RAIL_SPEED_LOSS: Final[float] = 0.30
RAIL_RESTITUTION: Final[float] = 1.0 - RAIL_SPEED_LOSS

# Middle-pocket opening on the top/bottom rails:
# basic horizontal rails exist only outside this x-interval.
MIDDLE_MOUTH_LEFT_X: Final[int] = 736
MIDDLE_MOUTH_RIGHT_X: Final[int] = 864

# Aiming system related files and logic
CUE_IMAGE_PATH: Final[str] = "assets/Cue.png"
MAX_POWER: Final[float] = 3500.0
MIN_POWER: Final[float] = 100.0
POWER_INCREMENT: Final[float] = 150.0
CUE_OFFSET: Final[int] = 415

# List of paths to the object balls images
STRIPE_BALL_PATH = "assets/flat_stripes_ball.png"
SOLID_BALL_PATH = "assets/flat_solid_ball.png"
EIGHT_BALL_PATH = "assets/flat_eight_ball.png"

# ================= SOUNDS =======================
# Sounds
SOUND_CUE_HIT_PATH: Final[str] = "assets/sounds/Ball_shot.wav"
SOUND_RAIL_HIT_PATH: Final[str] = "assets/sounds/Ball_rail_hit.wav"
SOUND_POCKET_PATH: Final[str] = "assets/sounds/Pool-ball-landing-into-the-pocket-close-576.wav"
SOUND_BALL_HIT_PATH: Final[str] = "assets/sounds/Ball_hits.wav"
SOUND_ACHIEVEMENT_PATH: Final[str] = "assets/sounds/Achievement_sound.wav"

# Volume (0.0 - 1.0)
SOUND_VOLUME_MASTER: Final[float] = 0.7
SOUND_VOLUME_CUE: Final[float] = 0.8
SOUND_VOLUME_RAIL: Final[float] = 0.6
SOUND_VOLUME_POCKET: Final[float] = 1.0
SOUND_VOLUME_BALL: Final[float] = 0.7
SOUND_VOLUME_ACHIEVEMENT: Final[float] = 1.0

# ================= Achievements ===================
ACHIEVEMENT_DISPLAY_TIME: Final[float] = 3.0
