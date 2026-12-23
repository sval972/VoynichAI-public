from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.check_preserved_staged_bytes_OP_v2 import run
run('E1005','release')
