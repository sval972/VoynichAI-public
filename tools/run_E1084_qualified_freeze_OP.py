from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E1084_io as io
from tools.E1084_lifecycle import freeze
for path,tag in [('data/metadata/E1084_acquisition_qualification.json','OP_E1084_acquisition_qualification_v1'),('data/metadata/E1084_response_cleanup_qualification.json','OP_E1084_response_cleanup_qualification_v1')]:
    io.guard(tag);q=io.read(path);assert q['status']=='PASS'
    for p,h in q['bindings'].items():assert io.sha(p)==h,p
freeze()
