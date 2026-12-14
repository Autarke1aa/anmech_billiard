from dataclasses import dataclass
from math import hypot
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
    """Ball state (geometric center, linear velocity, and spin).

    We keep a minimal rigid-sphere spin model:
      - wx, wy: in-plane angular velocity components (top/back spin relative to motion)
      - wz: spin about the vertical axis (side spin / english)
    """

    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0

    # Angular velocity components [rad/s]
    wx: float = 0.0
    wy: float = 0.0
    wz: float = 0.0

    radius: int = BALL_RADIUS


    # Base RGB for rendering (cue ball is bright; object balls may override)
    color: Tuple[int, int, int] = (245, 245, 245)
    # A body-fixed unit direction used for the spin marker and mass offset.
    marker_x: float = 0.0
    marker_y: float = -0.55
    marker_z: float = 0.83
    mass_offset: float = 0.0  # distance from the geometric center [px]

    @property
    def mass_offset_vector(self) -> Tuple[float, float, float]:
        """Return the world-space offset, with positive z away from the table."""
        direction_length = hypot(self.marker_x, self.marker_y, self.marker_z)
        if direction_length == 0.0:
            return 0.0, 0.0, 0.0
        scale = self.mass_offset / direction_length
        return scale * self.marker_x, scale * self.marker_y, scale * self.marker_z

    @property
    def position(self) -> Tuple[float, float]:
        return self.x, self.y

    @property
    def velocity(self) -> Tuple[float, float]:
        return self.vx, self.vy

    def set_velocity(self, vx: float, vy: float) -> None:
        self.vx = vx
        self.vy = vy

    def set_spin(self, wx: float, wy: float, wz: float) -> None:
        self.wx = wx
        self.wy = wy
        self.wz = wz

    def reset_motion(self) -> None:
        """Stop the ball and put any ballast directly below its center."""
        self.set_velocity(0.0, 0.0)
        self.set_spin(0.0, 0.0, 0.0)
        if self.mass_offset:
            self.marker_x, self.marker_y, self.marker_z = 0.0, 0.0, -1.0
        else:
            self.marker_x, self.marker_y, self.marker_z = 0.0, -0.55, 0.83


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
