from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
g='logs/storage_resume_2026_10_03/OP_E1007_framework_preparation_v1_guard.json';assert read(g)['worker_returncode']==1
old='tools/prepare_E1007_framework_OP.py';script=(R/old).read_text();marker="for role in ['A','B']:\n old='tools/E981_zip_'";start=script.index(marker)
prefix="""from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
f=read('data/metadata/E1006_code_freeze.json');reg=read('data/metadata/E1007_preregistration.json');bindings={}
def emit(old,new,t):
 ast.parse(t);(R/new).open('x',encoding='utf8',newline='\\n').write(t);bindings[old]=sha(old)
def get(p):
 h=reg['bindings'].get(p,f['bindings'].get(p));assert h and sha(p)==h;return (R/p).read_text()
"""
new='tools/complete_E1007_framework_v2_OP.py';body=prefix+script[start:];ast.parse(body);(R/new).open('x',encoding='utf8',newline='\n').write(body)
parts=['tools/'+n for n in ['E1007_headers_A.py','E1007_headers_B.py','E1007_io.py','E1007_request.py','E1007_source_controller.py','E1007_packet_A.py','E1007_packet_B.py','authorize_E1007_call.py','issue_E1007_launch_permit.py']]
write('data/metadata/E1007_framework_v2_preparation_note.json',dict(utc=now(),reason='Initial preparer stopped at a missing predecessor-freeze key for E981 ZIP code. Those original ZIP readers are explicitly bound by E1007 preregistration, not the E1006 release. Existing emitted source/header/packet files remain untouched; v2 completes only absent ZIP/reading files.',old_script_SHA256=sha(old),failed_guard_SHA256=sha(g),failed_log_SHA256=sha(g.replace('_guard.json','.log')),partial_emitted_bindings={p:sha(p)for p in parts},new_completion_script_SHA256=sha(new),original_preparation_result_absent=not(R/'data/metadata/E1007_framework_preparation.json').exists(),before_any_actual_request=True))
