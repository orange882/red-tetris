import sys
import os

path = os.path.dirname(os.path.abspath(__file__))
if path not in sys.path:
    sys.path.insert(0, os.path.join(path, "src"))

os.chdir(path)

from src.app import create_app

application = create_app()