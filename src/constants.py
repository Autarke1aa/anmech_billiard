from typing import Final, Tuple



WINDOW_SIZE: Final[Tuple[int, int]] = (1600, 1000)

#Table rectangle
TABLE_LEFT: Final[int] = 172
TABLE_RIGHT: Final[int] = 1428
TABLE_TOP: Final[int] = 156
TABLE_BOTTOM: Final[int] = 839

BACKGROUND_COLOR: Final[Tuple[int, int, int]] = (0, 0, 0)
BALL_RADIUS: Final[int] = 27

FRICTION_COEFF: Final[float] = 0.5
MIN_SPEED: Final[float] = 15

POWER_SCALE: Final[float] = 3.5
FPS: Final[int] = 60

TABLE_IMAGE_PATH: Final[str] = "assets/frozen_table.png"
CUEBALL_IMAGE_PATH: Final[str] = "assets/blood_cueball.png"

POCKET_RADIUS: Final[float] = BALL_RADIUS * 1.6

# Overlays that show the true hitboxes of the rails and pockets
DEBUG_OVERLAYS = False

# Shows the current coordinates of the cursor
SHOW_CURSOR = False

# Rail damping: fraction of speed lost on the normal component at each bounce
RAIL_SPEED_LOSS: Final[float] = 0.30
RAIL_RESTITUTION: Final[float] = 1.0 - RAIL_SPEED_LOSS

# Middle-pocket opening on the top/bottom rails:
# basic horizontal rails exist only outside this x-interval.
MIDDLE_MOUTH_LEFT_X: Final[int] = 736
MIDDLE_MOUTH_RIGHT_X: Final[int] = 864
# ---------------- Spin + cue UI (practice mode) ----------------

# Physics (document-based)
GRAVITY: Final[float] = 980.0  # px/s^2 effective gravity scale for friction in pixel units
MU_K_SLIDE: Final[float] = 0.22  # kinetic (sliding) friction coefficient
MU_R_ROLL: Final[float] = 0.015  # rolling resistance coefficient
MU_RAIL: Final[float] = 0.20     # cushion tangential friction coefficient

# Spin gains (dimensionless; scaled by v/R)
TOP_BACK_GAIN: Final[float] = 1.6   # maps spin widget vertical offset to topspin/backspin
SIDE_SPIN_GAIN: Final[float] = 2.0  # maps spin widget horizontal offset to side-spin (wz)

# Stop thresholds
MIN_SPIN: Final[float] = 0.5  # rad/s threshold below which we zero omega
MIN_SLIP: Final[float] = 1.0  # px/s threshold for considering slip ~ 0

# Messages
POT_MESSAGE_DURATION: Final[float] = 1.0

# UI layout
SPIN_WIDGET_RADIUS: Final[int] = 55
SPIN_WIDGET_MARGIN: Final[int] = 20

POWER_BAR_WIDTH: Final[int] = 220
POWER_BAR_HEIGHT: Final[int] = 14
POWER_BAR_MARGIN: Final[int] = 18
MAX_DRAG_DIST: Final[float] = 260.0  # px; caps power for UI + shot scaling
