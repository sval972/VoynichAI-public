from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,local,now
from tools.E844_io import read,decode,owned,WORKER
REG='data/metadata/E945_preregistration.json';FREEZE='data/metadata/E945_code_freeze.json';BASE='results/E945/v1'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason'];return g
def verify():
 r=read(REG);assert sha(r['source_PDF_path'])==r['source_PDF_SHA256']
 for name in [REG,FREEZE]:
  for p,h in read(name)['bindings'].items():assert sha(p)==h,p
 for f in read(FREEZE)['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
 premise=read('results/E942/v1/independent_audit.json');assert premise['P1']=='FIRST_PAGE_TEXT_LITERAL_COVERAGE_ONLY'and premise['prediction_pass']is True
def permit():
 verify();f=read(FREEZE);g=guard('OP_E945_launch_gate_v1');p=read(BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)and p['freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json')
