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
    radius: int = BALL_RADIUS

    # Angular velocity components (rad/s).
    # (wx, wy) control top/backspin through table friction; wz is side-spin (English).
    wx: float = 0.0
    wy: float = 0.0
    wz: float = 0.0

    # A single marker on the ball surface, tracked in world coordinates.
    # This makes the ball *visibly* spin without requiring true texture mapping.
    marker_x: float = 0.0
    marker_y: float = -0.55
    marker_z: float = 0.835

    @property
    def position(self) -> Tuple[float, float]:
        return self.x, self.y

    @property
    def velocity(self) -> Tuple[float, float]:
        return self.vx, self.vy

    @property
    def omega(self) -> Tuple[float, float, float]:
        return self.wx, self.wy, self.wz

    def set_velocity(self, vx: float, vy: float) -> None:
        self.vx = vx
        self.vy = vy

    def set_spin(self, wx: float, wy: float, wz: float) -> None:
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
