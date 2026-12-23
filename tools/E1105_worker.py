"""Fresh whole-value serializer actor; owned faults before any source callback."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1105_core import *
assert len(sys.argv)==5;v=actor_value(sys.argv[1],sys.argv[2],bool(int(sys.argv[3])),sys.argv[4])
if v is not None:sys.stdout.buffer.write(ascii_json(v)+b'\n')
