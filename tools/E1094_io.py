import re
from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
from tools.E1087_runtime import gate,context
BASE='results/E1094/v1';REG='data/metadata/E1094_preregistration.json';FREEZE='data/metadata/E1094_code_freeze.json';SPEC='data/metadata/E1094_input_spec.json';OWNED='data/metadata/E1094_owned_code_manifest_v1.json'
def guard(tag):
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert type(g['worker_returncode']) is int and g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def original():
    from tools.E1092_partial_preservation import check
    assert check()
def verify_map(pins):
    assert type(pins) is dict and pins
    for p,h in pins.items():assert type(p) is str and type(h) is str and re.fullmatch('[0-9a-f]{64}',h) and sha(p)==h,p
    original();return True
def verify(manifest=FREEZE,owned_pins=None,owned_capsule=None):
    assert manifest in [FREEZE,OWNED] and (manifest==OWNED or owned_pins is None and owned_capsule is None)
    assert verify_map(read(manifest)['bindings'] if owned_pins is None else owned_pins)
    assert context()=='controller'
    cap=read('data/metadata/E1087_code_freeze.json')['context_capsules']['controller'] if owned_capsule is None else owned_capsule
    assert gate(cap,'controller');return True
def permit():
    verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1094_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
def after(p):
    d=read(p['capture_receipt']);assert d['raw_path']==p['raw'] and d['original_path']==p['original'] and sha(p['raw'])==d['raw_SHA256'] and sha(p['original'])==d['original_SHA256'] and local(p['raw']).stat().st_size==d['raw_bytes'] and local(p['original']).stat().st_size==d['original_bytes'];return d
def inputs():
    permit();g=guard('OP_E1094_capture_receipt_v1');d=after(read(SPEC));assert d['creator_pid']==g['worker_pid'] and d['intent_SHA256']==sha(BASE+'/tool_intent.json')
def validate(p,owned):
    s=read(SPEC);assert type(p) is dict and set(p)==set(s) and type(owned) is bool
    for k in s:
        if k not in ['raw','original','capture_receipt']:assert type(p[k]) is type(s[k]) and canonical(p[k])==canonical(s[k])
    for key in ['raw','original','capture_receipt']:
        assert type(p[key]) is str
        if owned:assert local(p[key]).is_relative_to(local(BASE+'/qualification'))
    if not owned:assert p==s
    after(p)
def storage():
    paths=set()
    for folder,pattern in [('tools','*E1094*'),('data/metadata','E1094*'),('experiments','E1094*'),('reports','E1094*'),('results/E1094','*'),('logs/storage_resume_2026_10_03','OP_E1094*')]:paths.update(p for p in (R/folder).rglob(pattern) if p.is_file())
    n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
