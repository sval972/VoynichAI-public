from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1093_lifecycle import flow_intent
flow_intent('controller_BINARY')
