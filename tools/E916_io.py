from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.E844_io import owned,WORKER
REG='data/metadata/E916_preregistration.json';FREEZE='data/metadata/E916_code_freeze.json'
BASE='results/E916/v1'
def guard(tag):
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json')
    assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    return g
def verify():
    for name in [REG,FREEZE]:
        for p,h in read(name)['bindings'].items():assert sha(p)==h,p
    for v in read(FREEZE)['runtime_files']:
        assert hashlib.sha256(Path(v['path']).read_bytes()).hexdigest()==v['sha256']
def permit():
    verify();g=guard('OP_E916_launch_gate_v1');p=read(BASE+'/launch_permit.json')
    assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
    assert p['freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+read(FREEZE)['completed_freeze_guard_tag']+'_guard.json')
