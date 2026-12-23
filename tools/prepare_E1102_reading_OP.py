from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.E1102_lifecycle import prepare_reading
prepare_reading()
