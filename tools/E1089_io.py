from pathlib import Path
import os,json,re,hashlib
from tools.E896_common import R,local,read,write,sha,now
from tools import E1087_io as prior
from tools.E1087_runtime import gate,context
BASE='results/E1089/v1';SPEC='data/metadata/E1089_input_spec.json';REG='data/metadata/E1089_preregistration.json';FREEZE='data/metadata/E1089_code_freeze.json';OWNED_MANIFEST='data/metadata/E1089_owned_qualification_manifest_v2.json'
guard=prior.guard
def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def owned(p):
    q=local(p);assert q.is_relative_to(local(BASE+'/qualification'));return q
def env():
    e=prior.env();s=read(SPEC);e.update(FONTCONFIG_FILE=str(local(s['fontconfig_path'])),FONTCONFIG_PATH=str(local(s['fontconfig_path']).parent),XDG_CACHE_HOME=str(local('cache/E1089/xdg_cache')),XDG_DATA_HOME=str(local('cache/E1089/xdg_data')),TEMP=str(local('tmp')),TMP=str(local('tmp')));return e
def verify_map(pins):
    assert type(pins)is dict and pins
    for p,h in pins.items():assert type(p)is str and type(h)is str and re.fullmatch('[0-9a-f]{64}',h)and sha(p)==h,p
    assert prior.preserved();return True
def extra_runtime():
    m=read('data/metadata/E1089_renderer_resource_preparation.json');records={}
    for row in m['selected_static_inputs']:
        assert type(row['path'])is str and type(row['SHA256'])is str and digest(row['path'])==row['SHA256'];records[row['path']]=row['SHA256']
    return [dict(path=p,sha256=h)for p,h in sorted(records.items())]
def verify(manifest=FREEZE,expected_context=None,capsule_override=None,renderer_runtime_override=None):
    assert manifest in [FREEZE,OWNED_MANIFEST]and verify_map(read(manifest)['bindings'])
    name=expected_context or context();assert name==context()
    cap=read('data/metadata/E1087_code_freeze.json')['context_capsules'][name]if capsule_override is None else capsule_override;assert gate(cap,name)
    expected=read(manifest)['renderer_runtime_files']if renderer_runtime_override is None else renderer_runtime_override;assert extra_runtime()==expected;return True
def storage():
    paths=set()
    for d,g in [('tools','*E1089*'),('data/metadata','E1089*'),('experiments','E1089*'),('reports','E1089*'),('results/E1089','*'),('cache/E1089','*'),('logs/storage_resume_2026_10_03','OP_E1089*')]:paths.update(p for p in(R/d).rglob(g)if p.is_file())
    n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
