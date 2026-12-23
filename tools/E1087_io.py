from pathlib import Path
import sys,os,json,hashlib
from tools.E896_common import R,local,read,write,sha,now
from tools import E1085_io as prior
BASE='results/E1087/v1';SPEC='data/metadata/E1087_input_spec.json';REG='data/metadata/E1087_preregistration.json';FREEZE='data/metadata/E1087_code_freeze.json'
guard=prior.guard;env=prior.env
def owned(p):
    q=local(p);assert q.is_relative_to(local(read(SPEC)['owned_root']));return q
def normalized(p):return Path(p).resolve().as_posix()
def storage():
    paths=set()
    for d,g in [('tools','*E1087*'),('data/metadata','E1087*'),('experiments','E1087*'),('reports','E1087*'),('results/E1087','*'),('logs/storage_resume_2026_10_03','OP_E1087*')]:paths.update(p for p in(R/d).rglob(g)if p.is_file())
    n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
def preserved():
    from tools.E1086_partial_preservation import check
    assert check();return True
def verify_code():
    for n in [REG,FREEZE]:
        for p,h in read(n)['bindings'].items():assert sha(p)==h,p
    assert preserved()
