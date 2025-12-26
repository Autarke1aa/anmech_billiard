from dataclasses import dataclass
from typing import Tuple


from constants import *


@dataclass
class Table:
    """Rectangular playfield used for physics and pockets."""

    left: int
    right: int
    top: int
    bottom: int

    @property
    def width(self) -> int:
        return self.right - self.left

    @property
    def height(self) -> int:
        return self.bottom - self.top

    @property
    def center_x(self) -> float:
        return (self.left + self.right) / 2

    @property
    def center_y(self) -> float:
        return (self.top + self.bottom) / 2


@dataclass
class Ball:
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    # Angular velocity components (rad/s). We track in-plane spin (wx, wy)
    # that governs sliding -> rolling, and vertical spin (wz) that governs
    # "english" on cushions.
    wx: float = 0.0
    wy: float = 0.0
    wz: float = 0.0

    # Visual spin marker: a point on the ball surface, stored as a unit vector
    # in the ball's body frame. We integrate it with omega to render a spinning
    # dot even when the ball texture itself is rotationally symmetric.
    mx: float = 0.55
    my: float = 0.00
    mz: float = 0.835
    radius: int = BALL_RADIUS

    @property
    def position(self) -> Tuple[float, float]:
        return self.x, self.y

    @property
    def velocity(self) -> Tuple[float, float]:
        return self.vx, self.vy

    def set_velocity(self, vx: float, vy: float) -> None:
        self.vx = vx
        self.vy = vy

    def set_omega(self, wx: float, wy: float, wz: float) -> None:
        self.wx = wx
        self.wy = wy
        self.wz = wz


@dataclass
class Pocket:
    x: float
    y: float
    radius: float


@dataclass
class RailSegment:
    """Straight rail collider represented as a line segment."""
    x1: float
    y1: float
    x2: float
    y2: float