from typing import Final, Tuple



WINDOW_SIZE: Final[Tuple[int, int]] = (1600, 1000)

# Calibrated table rectangle (physics playfield)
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

POCKET_RADIUS: Final[float] = BALL_RADIUS * 1.6  # visible pocket radius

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