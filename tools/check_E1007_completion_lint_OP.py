from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.check_preserved_headers_staged_OP_v1 import run
run('E1007','completion')
