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

    @property
    def position(self) -> Tuple[float, float]:
        return self.x, self.y

    @property
    def velocity(self) -> Tuple[float, float]:
        return self.vx, self.vy

    def set_velocity(self, vx: float, vy: float) -> None:
        self.vx = vx
        self.vy = vy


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