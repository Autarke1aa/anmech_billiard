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

# ----------------------------
# Realistic spin + cloth model
# ----------------------------
# Mass is a 'game mass' (units are consistent within the simulation).
BALL_MASS: Final[float] = 1.0

# Gravitational acceleration in px/s^2 used to convert friction coefficients
# into accelerations. Tune this together with MU_* to get the 'feel' right.
GRAVITY: Final[float] = 1200.0

# Cloth friction (Coulomb). MU_SLIDE dominates the slip -> roll transition.
MU_SLIDE: Final[float] = 0.20
# Rolling resistance: slow bleed even in pure rolling.
MU_ROLL: Final[float] = 0.015

# Cushion tangential friction controls how strongly English affects the rebound.
MU_RAIL: Final[float] = 0.25

# Torsional damping for side spin (1/s).
SPIN_Z_DAMP: Final[float] = 0.9

# Shot + spin scaling (purely for gameplay tuning).
MAX_PULLBACK_PX: Final[int] = 260
# Side-spin magnitude per unit offset; effective wz ~ SIDE_SPIN_FACTOR * speed / R.
SIDE_SPIN_FACTOR: Final[float] = 2.2
# Top/back-spin factor: roll_multiplier = 1 + TOP_BACK_FACTOR * sy, where sy in [-1,1].
TOP_BACK_FACTOR: Final[float] = 2.0

# ----------------------------
# UI widgets
# ----------------------------
# Spin selector (a small cue ball widget placed on the right edge).
SPIN_WIDGET_RADIUS: Final[int] = 55
SPIN_WIDGET_MARGIN: Final[int] = 30
SPIN_DOT_RADIUS: Final[int] = 7

# Cue rendering
CUE_LENGTH_PX: Final[int] = 420
CUE_THICKNESS_PX: Final[int] = 10
CUE_TIP_GAP_PX: Final[int] = 6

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
