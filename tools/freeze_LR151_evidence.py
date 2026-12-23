from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR151_io import freeze_evidence
freeze_evidence()
