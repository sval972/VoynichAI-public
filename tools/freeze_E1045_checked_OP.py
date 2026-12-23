from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1045_io as io
q=io.read('data/metadata/E1045_release_qualification.json');assert q['status']=='PASS'and q['whole_aggregate_byte_upper_bound']<=4096;io.guard('OP_E1045_release_qualification_v1')
for p,h in q['bindings'].items():assert io.sha(p)==h
from tools.E1045_lifecycle import freeze
freeze()
