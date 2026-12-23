from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E910_io as io
from tools.E910_gate import prepare
prepare(io.REG,io.BASE+'/work',io.BASE+'/independent_pre_view_audit.json')
print('E910 independent full pre-view gate complete; no source frame viewed.')
