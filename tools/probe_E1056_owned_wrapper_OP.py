from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1056_io as io
io.local(io.BASE).mkdir(parents=True,exist_ok=False)
io.run_bundled('tools/probe_E1056_owned_engines_OP.py',io.BASE+'/owned_probe_controller',30)
print('E1056 owned probe child ended0; private diagnostics retained.')
