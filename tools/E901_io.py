from pathlib import Path
import sys,hashlib,json
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
REG='data/metadata/E901_preregistration.json'
FREEZE='data/metadata/E901_code_freeze.json'
BASE='results/E901/v1'
NAMES=['split','yale','registration','exposure','reuse','acquisition','validation','seal']
def guard(tag):
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json')
    assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    return g
def verify():
    for reg in [REG,FREEZE]:
        for p,h in read(reg)['bindings'].items():assert sha(p)==h,p
    for f in read(FREEZE)['runtime_files']:
        assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
def permit():
    verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E901_launch_gate_v1')
    assert p['freeze_sha256']==sha(FREEZE) and p['creator_pid']==g['worker_pid']
    assert p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/OP_E901_freeze_v1_guard.json')
