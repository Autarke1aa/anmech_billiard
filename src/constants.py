from typing import Final, Tuple



WINDOW_SIZE: Final[Tuple[int, int]] = (1600, 1000)

#Table rectangle
TABLE_LEFT: Final[int] = 172
TABLE_RIGHT: Final[int] = 1428
TABLE_TOP: Final[int] = 156
TABLE_BOTTOM: Final[int] = 839

BACKGROUND_COLOR: Final[Tuple[int, int, int]] = (0, 0, 0)
BALL_RADIUS: Final[int] = 27

# -----------------------------------------------------------------------------
# Physics tuning (screen units: pixels, seconds)
# -----------------------------------------------------------------------------
# The physics model follows the equations in pasted.txt:
# - sliding friction is Coulomb: |F| = mu_k m g, opposite v_slip
# - v_slip reaches 0 in finite time (linear decay)
# - after v_slip ~ 0, we apply a separate rolling-resistance model.

BALL_MASS: Final[float] = 1.0  # arbitrary mass scale (impulses use m)

# "Gravity" scale in px/s^2. This sets the *time scale* of friction.
# Larger => stronger friction for the same mu.
G_PIX: Final[float] = 1200.0

# Cloth friction coefficients
MU_K_SLIDE: Final[float] = 0.20   # kinetic (sliding) friction
MU_R_ROLL: Final[float] = 0.015   # rolling resistance (much smaller than MU_K)

# Cushion contact friction and restitution
MU_RAIL: Final[float] = 0.25
RAIL_SPEED_LOSS: Final[float] = 0.30
RAIL_RESTITUTION: Final[float] = 1.0 - RAIL_SPEED_LOSS

# Spin damping (air + internal dissipation), exponential in time
SPIN_Z_DAMP: Final[float] = 1.6

# How efficiently an off-center cue strike converts impulse into angular speed.
# (1.0 is the ideal rigid-body impulse model; lower values give a more
# controllable, game-friendly response.)
SPIN_GAIN_INPLANE: Final[float] = 0.55
SPIN_GAIN_Z: Final[float] = 0.45

# Numerical thresholds
REST_EPS_V: Final[float] = 6.0     # px/s
REST_EPS_W: Final[float] = 0.6     # rad/s
SLIP_EPS: Final[float] = 1.0       # px/s

POWER_SCALE: Final[float] = 6.5
FPS: Final[int] = 60

TABLE_IMAGE_PATH: Final[str] = "assets/frozen_table.png"
CUEBALL_IMAGE_PATH: Final[str] = "assets/blood_cueball.png"

POCKET_RADIUS: Final[float] = BALL_RADIUS * 1.6

# Overlays that show the true hitboxes of the rails and pockets
DEBUG_OVERLAYS = False

# Shows the current coordinates of the cursor
SHOW_CURSOR = False

# -----------------------------------------------------------------------------
# UI (spin selector + cue)
# -----------------------------------------------------------------------------
SPIN_WIDGET_RADIUS: Final[int] = 56
SPIN_WIDGET_MARGIN: Final[int] = 18

# Cue drawing
CUE_DRAW_LENGTH: Final[int] = 520
CUE_TIP_GAP: Final[float] = 6.0
MAX_PULLBACK_DIST: Final[float] = 280.0

# Visual ball "spin dot" size
SPIN_DOT_RADIUS: Final[int] = 5

# Middle-pocket opening on the top/bottom rails:
# basic horizontal rails exist only outside this x-interval.
MIDDLE_MOUTH_LEFT_X: Final[int] = 736
MIDDLE_MOUTH_RIGHT_X: Final[int] = 864