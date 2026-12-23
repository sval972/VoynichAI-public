from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.E623_blind_union_support import symbolic
symbolic(False)
