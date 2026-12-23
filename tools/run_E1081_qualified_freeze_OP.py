from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E1081_io as io
from tools.E1081_lifecycle import freeze
io.guard('OP_E1081_response_cleanup_qualification_v1');q=io.read('data/metadata/E1081_response_cleanup_qualification.json');assert q['status']=='PASS'and not q['unraisable_exceptions']
for p,h in q['bindings'].items():assert io.sha(p)==h,p
freeze()
