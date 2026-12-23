from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E1037_io as io
io.guard('OP_E1037_preflight_qualification_v1');q=io.read('data/metadata/E1037_preflight_qualification.json');assert q['status']=='PASS'
for p,h in q['bindings'].items():assert io.sha(p)==h
from tools.E1037_lifecycle import freeze
freeze()
