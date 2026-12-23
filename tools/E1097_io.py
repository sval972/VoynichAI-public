from tools.E896_common import R,local,sha,read,write,now
from tools.E1096_technical_preservation import check
BASE='results/E1097/v1';OWNED='data/metadata/E1097_owned_manifest.json';FREEZE='data/metadata/E1097_code_freeze.json';PROFILE='data/metadata/E1097_stage_profile.json'
def verify(manifest=FREEZE):
    assert manifest in [OWNED,FREEZE];m=read(manifest);assert all(sha(p)==h for p,h in m['bindings'].items());assert check();return True
def guard(tag,code=0):
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert type(g['worker_returncode']) is int and g['worker_returncode']==code and not g['stop_reason'] and not g['storage_events'];return g
def storage():
    paths=set()
    for folder,pat in [('tools','*E1097*'),('data/metadata','E1097*'),('results/E1097','*'),('reports','E1097*'),('experiments','E1097*'),('logs/storage_resume_2026_10_03','OP_E1097*')]:paths.update(p for p in (R/folder).rglob(pat) if p.is_file())
    n=sum(p.stat().st_size for p in paths);s=read('data/metadata/E1097_input_spec.json');assert n+s['reserve']<s['artifact_cap'];return n
