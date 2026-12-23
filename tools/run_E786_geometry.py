from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.E786_io import verify,supervise
verify();supervise('tools/inspect_E786_geometry.py',60,'logs/E786_geometry_supervisor.json')
