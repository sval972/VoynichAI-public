from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1056_io as io
io.run_bundled('tools/qualify_E1056.py',io.BASE+'/qualification_controller',120)
print('E1056 formal qualification child ended0; complete private diagnostics retained.')
