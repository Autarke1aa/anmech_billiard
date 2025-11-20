import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from entities import *
from physics import *
from constants import *
from ui import *
from game import run

if __name__ == "__main__":
    run()