from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.E1082_lifecycle import prepare_pair_view
prepare_pair_view()
