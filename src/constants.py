from typing import Final, Tuple


WINDOW_SIZE: Final[Tuple[int, int]] = (1600, 1000)

# Table rectangle
TABLE_LEFT: Final[int] = 172
TABLE_RIGHT: Final[int] = 1428
TABLE_TOP: Final[int] = 156
TABLE_BOTTOM: Final[int] = 839

BACKGROUND_COLOR: Final[Tuple[int, int, int]] = (0, 0, 0)
BALL_RADIUS: Final[int] = 27
MAX_MASS_OFFSET_RATIO: Final[float] = 0.25

MIN_SPEED: Final[float] = 15

POWER_SCALE: Final[float] = 10
FPS: Final[int] = 60
MAX_PHYSICS_STEP: Final[float] = 1 / 240  # s

TABLE_IMAGE_PATH: Final[str] = "assets/pool_table.png"
CUEBALL_IMAGE_PATH: Final[str] = "assets/blood_cueball.png"

POCKET_RADIUS: Final[float] = BALL_RADIUS * 1.6

# Overlays that show the true hitboxes of the rails and pockets
DEBUG_OVERLAYS = False

# Rail damping: fraction of speed lost on the normal component at each bounce
RAIL_SPEED_LOSS: Final[float] = 0.30
RAIL_RESTITUTION: Final[float] = 1.0 - RAIL_SPEED_LOSS

# Middle-pocket opening on the top/bottom rails:
# basic horizontal rails exist only outside this x-interval.
MIDDLE_MOUTH_LEFT_X: Final[int] = 736
MIDDLE_MOUTH_RIGHT_X: Final[int] = 864
# ---------------- Spin + cue UI (practice mode) ----------------

# Physics (document-based)
# px/s^2 effective gravity scale for friction in pixel units
GRAVITY: Final[float] = 1500.0
MU_K_SLIDE: Final[float] = 0.34  # kinetic (sliding) friction coefficient
MU_RAIL: Final[float] = 0.20     # cushion tangential friction coefficient
ROLLING_DAMPING_RATE: Final[float] = 7 / 15  # rotational damping divided by mR² [1/s]

# Ball-ball restitution (phenomenological; 1.0 = perfectly elastic)
BALL_RESTITUTION: Final[float] = 0.93

# Repositioning speed when moving balls by keyboard [px/s]
REPOSITION_SPEED: Final[float] = 300.0

# Spin gains (dimensionless; scaled by v/R)
# maps spin widget vertical offset to topspin/backspin
TOP_BACK_GAIN: Final[float] = 1.6
# maps spin widget horizontal offset to side-spin (wz)
SIDE_SPIN_GAIN: Final[float] = 2.0

# Stop thresholds
MIN_SPIN: Final[float] = 0.5  # rad/s threshold below which we zero omega
MIN_SLIP: Final[float] = 1.0  # px/s threshold for considering slip ~ 0
BALLAST_REST_ANGLE: Final[float] = 1.0  # degrees from the stable, downward axis

# Messages
POT_MESSAGE_DURATION: Final[float] = 1.0

# UI layout
SPIN_WIDGET_RADIUS: Final[int] = 55
SPIN_WIDGET_MARGIN: Final[int] = 20

POWER_BAR_WIDTH: Final[int] = 220
POWER_BAR_HEIGHT: Final[int] = 14
POWER_BAR_MARGIN: Final[int] = 18
MAX_DRAG_DIST: Final[float] = 260.0  # px; caps power for UI + shot scaling
