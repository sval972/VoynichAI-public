from pathlib import Path
import os,hashlib
from tools.E896_common import R,read,write,sha,now,local
BASE='results/E1096/v1';SPEC='data/metadata/E1096_input_spec.json';REG='data/metadata/E1096_preregistration.json';FREEZE='data/metadata/E1096_code_freeze.json';OWNED='data/metadata/E1096_owned_code_manifest_v1.json';PROFILE='data/metadata/E1096_stage_profile_v1.json'
def preserved():
    from tools.E1095_technical_preservation import check
    assert check();return True
def verify_map(pins,trace=None):
    assert type(pins) is dict and pins
    for p,h in pins.items():
        q=local(p)
        actual=sha(p) if trace is None else trace.digest(q.as_posix(),'ENTRY_BINDING')
        assert actual==h,p
    assert preserved();return True
def verify(manifest=FREEZE,trace=None):
    assert manifest in [FREEZE,OWNED] and verify_map(read(manifest)['bindings'],trace);return True
def guard(tag):
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert type(g['worker_returncode']) is int and g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def env():
    e=dict(os.environ);e.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(R/'tmp'),TMP=str(R/'tmp'),XDG_CACHE_HOME=str(R/'cache'));return e
def storage():
    paths=set()
    for folder,pattern in [('tools','*E1096*'),('data/metadata','E1096*'),('experiments','E1096*'),('reports','E1096*'),('results/E1096','*'),('logs/storage_resume_2026_10_03','OP_E1096*')]:paths.update(p for p in (R/folder).rglob(pattern) if p.is_file())
    n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
