from dataclasses import dataclass, field
from typing import Tuple, List, Optional, Dict
from enum import Enum, auto

from constants import BALL_RADIUS


@dataclass
class Table:
    """Rectangular playfield used for physics and pockets.

    Coordinates are given in window pixels. The rectangle describes
    the inner area where the balls are allowed to move.
    """

    left: int
    right: int
    top: int
    bottom: int

    @property
    def width(self) -> int:
        """Width of the inner playfield in pixels."""
        return self.right - self.left

    @property
    def height(self) -> int:
        """Height of the inner playfield in pixels."""
        return self.bottom - self.top

    @property
    def center_x(self) -> float:
        """X coordinate of the playfield centre."""
        return (self.left + self.right) / 2

    @property
    def center_y(self) -> float:
        """Y coordinate of the playfield centre."""
        return (self.top + self.bottom) / 2


@dataclass
class Ball:
    """A billiard ball with position, velocity and collision radius.

    Coordinates are stored in window pixels, velocities in pixels per second.
    """

    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    radius: int = BALL_RADIUS

    @property
    def position(self) -> Tuple[float, float]:
        """Current (x, y) position of the ball."""
        return self.x, self.y

    @property
    def velocity(self) -> Tuple[float, float]:
        """Current (vx, vy) velocity of the ball."""
        return self.vx, self.vy

    def set_velocity(self, vx: float, vy: float) -> None:
        """Set both velocity components at once."""
        self.vx = vx
        self.vy = vy


@dataclass
class Pocket:
    """Circular pocket that pots balls when they enter its radius."""

    x: float
    y: float
    radius: float


@dataclass
class RailSegment:
    """Straight rail collider represented as a line segment.

    The segment is used only for physics and debugging overlays.
    """

    x1: float
    y1: float
    x2: float
    y2: float


class BallGroup(Enum):
    """Logical group of a ball in 8-ball."""
    CUE = auto()
    SOLID = auto()
    STRIPE = auto()
    EIGHT = auto()


class PlayerGroup(Enum):
    """Assigned group for each player."""
    UNDECIDED = auto()
    SOLIDS = auto()
    STRIPES = auto()


@dataclass
class BallInfo:
    """Logical wrapper around a physical Ball."""
    number: int
    group: BallGroup
    ball: Ball
    pocketed: bool = False


@dataclass
class ShotLog:
    """Events that happen during a single shot."""
    first_hit: Optional[int] = None      # ball number
    pocketed: List[int] = field(default_factory=list)
    scratch: bool = False                # cue ball potted


@dataclass
class Achievement:
    """Информация о достижении."""
    name: str
    description: str
    unlocked_by: Optional[int] = None  # Player ID
    unlocked_time: Optional[float] = None  # Time of unlocking
    
@dataclass
class PlayerStats:
    """Статистика игрока."""
    consecutive_pots: int = 0  # In a row
    current_streak: int = 0    #
    total_pots: int = 0        # Total amount of clogged balls


@dataclass
class EightBallState:
    """High–level state for an 8-ball game."""
    table: Table
    balls: Dict[int, BallInfo]
    current_player: int = 0              # 0 or 1
    player_groups: List[PlayerGroup] = field(
        default_factory=lambda: [PlayerGroup.UNDECIDED,
                                 PlayerGroup.UNDECIDED]
    )
    game_over: bool = False
    winner: Optional[int] = None
    shot_log: ShotLog = field(default_factory=ShotLog)
    player_stats: List[PlayerStats] = field(
        default_factory=lambda: [PlayerStats(), PlayerStats()]
    )
    achievements: List[Achievement] = field(
        default_factory=lambda: [
            Achievement("Три в ряд", "Забей 3 шара подряд"),
        ]
    )