from __future__ import annotations

from dataclasses import dataclass, field
from typing import Tuple, List, Optional, Dict
from enum import Enum, auto

from constants import BALL_RADIUS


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
    """Billiard ball with translation + rotation.

    The simulation is "2.5D":
      - x,y and v_x,v_y are in the table plane (window pixels)
      - angular velocity omega = (omega_x, omega_y, omega_z) is a full 3D
        vector in world/screen coordinates (rad/s)
      - orientation is stored as a unit quaternion q (w,x,y,z) representing
        the rotation from body frame to world/screen frame.
    """

    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    radius: int = BALL_RADIUS

    # Angular velocity (world coordinates), rad/s
    omega_x: float = 0.0
    omega_y: float = 0.0
    omega_z: float = 0.0

    # Orientation quaternion (body -> world)
    q_w: float = 1.0
    q_x: float = 0.0
    q_y: float = 0.0
    q_z: float = 0.0

    @property
    def position(self) -> Tuple[float, float]:
        return self.x, self.y

    @property
    def velocity(self) -> Tuple[float, float]:
        return self.vx, self.vy

    def set_velocity(self, vx: float, vy: float) -> None:
        self.vx = vx
        self.vy = vy

    def set_omega(self, ox: float, oy: float, oz: float) -> None:
        self.omega_x = ox
        self.omega_y = oy
        self.omega_z = oz

    def reset_motion(self) -> None:
        self.vx = 0.0
        self.vy = 0.0
        self.omega_x = 0.0
        self.omega_y = 0.0
        self.omega_z = 0.0

    def normalize_quaternion(self) -> None:
        n2 = self.q_w * self.q_w + self.q_x * self.q_x + self.q_y * self.q_y + self.q_z * self.q_z
        if n2 <= 0.0:
            self.q_w, self.q_x, self.q_y, self.q_z = 1.0, 0.0, 0.0, 0.0
            return
        inv = n2 ** -0.5
        self.q_w *= inv
        self.q_x *= inv
        self.q_y *= inv
        self.q_z *= inv


@dataclass
class Pocket:
    """Circular pocket that pots balls when they enter its radius."""

    x: float
    y: float
    radius: float


@dataclass
class RailSegment:
    """Kept for backward compatibility (no longer used in the standard table)."""

    x1: float
    y1: float
    x2: float
    y2: float


class BallGroup(Enum):
    CUE = auto()
    SOLID = auto()
    STRIPE = auto()
    EIGHT = auto()


class PlayerGroup(Enum):
    UNDECIDED = auto()
    SOLIDS = auto()
    STRIPES = auto()


@dataclass
class BallInfo:
    number: int
    group: BallGroup
    ball: Ball
    pocketed: bool = False


@dataclass
class ShotLog:
    first_hit: Optional[int] = None
    pocketed: List[int] = field(default_factory=list)
    scratch: bool = False


@dataclass
class Achievement:
    name: str
    description: str
    unlocked_by: Optional[int] = None
    unlocked_time: Optional[float] = None


@dataclass
class PlayerStats:
    consecutive_pots: int = 0
    current_streak: int = 0
    total_pots: int = 0


@dataclass
class EightBallState:
    table: Table
    balls: Dict[int, BallInfo]
    current_player: int = 0
    player_groups: List[PlayerGroup] = field(
        default_factory=lambda: [PlayerGroup.UNDECIDED, PlayerGroup.UNDECIDED]
    )
    game_over: bool = False
    winner: Optional[int] = None
    shot_log: ShotLog = field(default_factory=ShotLog)
    player_stats: List[PlayerStats] = field(default_factory=lambda: [PlayerStats(), PlayerStats()])
    achievements: List[Achievement] = field(
        default_factory=lambda: [Achievement("Три в ряд", "Забей 3 шара подряд")]
    )
