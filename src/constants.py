from __future__ import annotations

from typing import Final, Tuple
import os
import sys


def resource_path(relative: str) -> str:
    """Return absolute path to a resource.

    Works both when running from source and from a PyInstaller bundle.
    """
    if hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS  # type: ignore[attr-defined]
    else:
        # When running from source, constants.py is in src/ (or project root)
        # and assets live at project root.
        base_path = os.path.dirname(os.path.dirname(__file__))
        if not os.path.isdir(os.path.join(base_path, "assets")):
            # Fallback: constants.py is already at project root
            base_path = os.path.dirname(__file__)

    return os.path.join(base_path, relative)


# ----------------------------------------------------------------------
# Window / layout
# ----------------------------------------------------------------------

WINDOW_SIZE: Final[Tuple[int, int]] = (1280, 720)

# Reserve a right margin for UI (spin selector, HUD)
RIGHT_PANEL_W: Final[int] = 260

# Inner playfield rectangle (where balls are allowed to roll)
TABLE_LEFT: Final[int] = 60
TABLE_RIGHT: Final[int] = WINDOW_SIZE[0] - RIGHT_PANEL_W
TABLE_TOP: Final[int] = 80
TABLE_BOTTOM: Final[int] = 560

# Pocket geometry (in playfield coordinates)
# (These are "pocket mouth" centers used both for rendering and potting.)

# ----------------------------------------------------------------------
# Rendering colors (procedural table)
# ----------------------------------------------------------------------

BACKGROUND_COLOR: Final[Tuple[int, int, int]] = (10, 10, 12)
FELT_COLOR: Final[Tuple[int, int, int]] = (20, 95, 55)
FELT_HILIGHT: Final[Tuple[int, int, int]] = (25, 110, 65)
RAIL_COLOR: Final[Tuple[int, int, int]] = (85, 45, 20)
RAIL_HILIGHT: Final[Tuple[int, int, int]] = (115, 65, 30)
POCKET_COLOR: Final[Tuple[int, int, int]] = (12, 12, 12)
DIAMOND_COLOR: Final[Tuple[int, int, int]] = (220, 220, 220)

UI_TEXT_COLOR: Final[Tuple[int, int, int]] = (245, 245, 245)
UI_BG_COLOR: Final[Tuple[int, int, int]] = (0, 0, 0)

AIM_LINE_COLOR: Final[Tuple[int, int, int]] = (235, 220, 110)

DEBUG_OVERLAYS: Final[bool] = False
SHOW_CURSOR: Final[bool] = False

# ----------------------------------------------------------------------
# Ball geometry / physics
# ----------------------------------------------------------------------

BALL_RADIUS: Final[int] = 22
POCKET_RADIUS: Final[float] = BALL_RADIUS * 2.05

FPS: Final[int] = 60

# Restitution and friction model tuning
BALL_RESTITUTION: Final[float] = 0.94
RAIL_RESTITUTION: Final[float] = 0.88

# Ball-ball contact friction (tangential impulse limit)
BALL_CONTACT_FRICTION: Final[float] = 0.18

# Rail (cushion) tangential friction
RAIL_FRICTION: Final[float] = 0.22

# Cloth model
# The sliding friction is modelled as a *constant* deceleration (pixels/s^2)
# applied against slip velocity at the cloth contact point.
CLOTH_SLIDE_ACCEL: Final[float] = 2800.0

# Additional weak rolling resistance when close to rolling (pixels/s^2)
CLOTH_ROLL_ACCEL: Final[float] = 120.0

# Damping of vertical-axis spin (side spin) per second
SPIN_Z_DAMP: Final[float] = 1.4

MIN_SPEED: Final[float] = 10.0

# ----------------------------------------------------------------------
# Shot control (power + spin selector)
# ----------------------------------------------------------------------

MAX_POWER: Final[float] = 3200.0
MIN_POWER: Final[float] = 140.0
POWER_INCREMENT: Final[float] = 140.0

# Spin selector (8 Ball Pool style)
SPIN_WIDGET_RADIUS: Final[int] = 62
SPIN_WIDGET_MAX_OFFSET_FRAC: Final[float] = 0.78
SPIN_WIDGET_DOT_RADIUS: Final[int] = 7
SPIN_WIDGET_CENTER: Final[Tuple[int, int]] = (
    TABLE_RIGHT + RIGHT_PANEL_W // 2,
    210,
)

# How strongly the selected offset affects initial spin
SPIN_TB_SCALE: Final[float] = 1.25  # top/back
SPIN_SIDE_SCALE: Final[float] = 1.35  # left/right

# ----------------------------------------------------------------------
# Sounds
# ----------------------------------------------------------------------

SOUND_CUE_HIT_PATH: Final[str] = resource_path("assets/sounds/Cue_hit.wav")
SOUND_RAIL_HIT_PATH: Final[str] = resource_path("assets/sounds/Ball_rail_hit.wav")
SOUND_POCKET_PATH: Final[str] = resource_path(
    "assets/sounds/Pool-ball-landing-into-the-pocket-close-576.wav"
)
SOUND_BALL_HIT_PATH: Final[str] = resource_path("assets/sounds/Ball_hits.wav")
SOUND_ACHIEVEMENT_PATH: Final[str] = resource_path("assets/sounds/Achievement_sound.wav")

SOUND_VOLUME_MASTER: Final[float] = 0.7
SOUND_VOLUME_CUE: Final[float] = 0.8
SOUND_VOLUME_RAIL: Final[float] = 0.6
SOUND_VOLUME_POCKET: Final[float] = 1.0
SOUND_VOLUME_BALL: Final[float] = 0.7
SOUND_VOLUME_ACHIEVEMENT: Final[float] = 1.0

# Achievements
ACHIEVEMENT_DISPLAY_TIME: Final[float] = 3.0
