from typing import Final, Tuple, Dict
import os
import sys


def resource_path(relative: str) -> str:
    """Return absolute path to a resource.

    Works both when running from source and from a PyInstaller bundle.
    """
    if hasattr(sys, "_MEIPASS"):
        # When bundled by PyInstaller, _MEIPASS points to the temporary folder
        base_path = sys._MEIPASS  # type: ignore[attr-defined]
    else:
        # In normal runs constants.py lives in src/, and assets folder is at the project root
        # project_root/
        #   assets/
        #   src/
        base_path = os.path.dirname(os.path.dirname(__file__))

    return os.path.join(base_path, relative)


# Window
WINDOW_SIZE: Final[Tuple[int, int]] = (1600, 1000)

# Rectangular bounds of the table (in window coordinates, pixels)
TABLE_LEFT: Final[int] = 172
TABLE_RIGHT: Final[int] = 1428
TABLE_TOP: Final[int] = 156
TABLE_BOTTOM: Final[int] = 839

# Basic colors
BACKGROUND_COLOR: Final[Tuple[int, int, int]] = (0, 0, 0)

# UI and debug overlay colors
UI_TEXT_COLOR: Final[Tuple[int, int, int]] = (255, 255, 255)
UI_BG_COLOR: Final[Tuple[int, int, int]] = (0, 0, 0)

DEBUG_TABLE_RECT_COLOR: Final[Tuple[int, int, int]] = (255, 0, 0)
DEBUG_SEGMENT_COLOR: Final[Tuple[int, int, int]] = (255, 0, 255)
DEBUG_POCKET_COLOR: Final[Tuple[int, int, int]] = (0, 0, 0)

# Aiming line color
AIM_LINE_COLOR: Final[Tuple[int, int, int]] = (255, 255, 0)

# Physics
BALL_RADIUS: Final[int] = 27
FRICTION_COEFF: Final[float] = 0.5
MIN_SPEED: Final[float] = 15.0

POWER_SCALE: Final[float] = 3.5
FPS: Final[int] = 60

# Table texture and cue ball
TABLE_IMAGE_PATH: Final[str] = resource_path("assets/frozen_table.png")
CUEBALL_IMAGE_PATH: Final[str] = resource_path("assets/blood_cueball.png")

# Pocket radius
POCKET_RADIUS: Final[float] = BALL_RADIUS * 1.6

# Whether to display debug overlays (table hitboxes, pockets etc.)
DEBUG_OVERLAYS: Final[bool] = False

# Whether to display cursor coordinates
SHOW_CURSOR: Final[bool] = False

# Speed loss on rail hit:
# fraction of speed lost in the normal component at each bounce
RAIL_SPEED_LOSS: Final[float] = 0.30
RAIL_RESTITUTION: Final[float] = 1.0 - RAIL_SPEED_LOSS

# Opening for the middle pockets on the top / bottom rails:
# normal horizontal rails exist only outside this x-range.
MIDDLE_MOUTH_LEFT_X: Final[int] = 736
MIDDLE_MOUTH_RIGHT_X: Final[int] = 864

# Aiming system related files and logic
CUE_IMAGE_PATH: Final[str] = resource_path("assets/Cue.png")
MAX_POWER: Final[float] = 3500.0
MIN_POWER: Final[float] = 100.0
POWER_INCREMENT: Final[float] = 150.0
CUE_OFFSET: Final[int] = 415

# Paths to object ball images
STRIPE_BALL_PATH: Final[str] = resource_path("assets/flat_stripes_ball.png")
SOLID_BALL_PATH: Final[str] = resource_path("assets/flat_solid_ball.png")
EIGHT_BALL_PATH: Final[str] = resource_path("assets/flat_eight_ball.png")

# Sound paths
SOUND_CUE_HIT_PATH: Final[str] = resource_path("assets/sounds/Cue_hit.wav")
SOUND_RAIL_HIT_PATH: Final[str] = resource_path(
    "assets/sounds/Ball_rail_hit.wav")
SOUND_POCKET_PATH: Final[str] = resource_path(
    "assets/sounds/Pool-ball-landing-into-the-pocket-close-576.wav"
)
SOUND_BALL_HIT_PATH: Final[str] = resource_path("assets/sounds/Ball_hits.wav")
SOUND_ACHIEVEMENT_PATH: Final[str] = resource_path(
    "assets/sounds/Achievement_sound.wav"
)

# Volumes (0.0–1.0)
SOUND_VOLUME_MASTER: Final[float] = 0.7
SOUND_VOLUME_CUE: Final[float] = 0.8
SOUND_VOLUME_RAIL: Final[float] = 0.6
SOUND_VOLUME_POCKET: Final[float] = 1.0
SOUND_VOLUME_BALL: Final[float] = 0.7
SOUND_VOLUME_ACHIEVEMENT: Final[float] = 1.0

# Achievement system
ACHIEVEMENT_DISPLAY_TIME: Final[float] = 3.0
