# tests/conftest.py
import os
import sys
from typing import List

import pytest

# Make "src" importable
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
SRC_DIR = os.path.join(PROJECT_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from constants import (
    TABLE_LEFT,
    TABLE_RIGHT,
    TABLE_TOP,
    TABLE_BOTTOM,
    POCKET_RADIUS,
)
from entities import Table
from physics import create_standard_pockets
from rules import create_eightball_state, EightBallState


@pytest.fixture
def table() -> Table:
    """Basic table fixture matching the real game geometry."""
    return Table(
        left=TABLE_LEFT,
        right=TABLE_RIGHT,
        top=TABLE_TOP,
        bottom=TABLE_BOTTOM,
    )


@pytest.fixture
def pockets(table) -> List:
    """Pockets created in the same way as in the main game."""
    return create_standard_pockets(table, POCKET_RADIUS)


@pytest.fixture
def game_state(table: Table) -> EightBallState:
    """Fresh 8-ball game state used for rules tests."""
    return create_eightball_state(table)
