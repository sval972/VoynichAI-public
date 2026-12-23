from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1092_io as io
q=io.read('data/metadata/E1092_closed_run_qualification.json');assert q['status']=='PASS' and io.verify_map(q['bindings'])
io.guard('OP_E1092_closed_run_qualification_v1')
from tools.E1092_lifecycle import freeze
freeze()
