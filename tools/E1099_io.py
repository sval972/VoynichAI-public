"""Managed return/local JSON stage only; no PDF capsule or reviewed-network claim."""
import re
from tools.E896_common import R,local,sha,now,read,write
from tools.E991_ledger_io import canonical
from tools.E1096_runtime import gate
BASE='results/E1099/v1';REG='data/metadata/E1099_preregistration.json';FREEZE='data/metadata/E1099_code_freeze.json';SPEC='data/metadata/E1099_input_spec.json';OWNED='data/metadata/E1099_owned_manifest_v2.json';PROFILE='data/metadata/E1099_stage_profile_v2.json';LAST_GATE=None
def guard(tag):
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert type(g['worker_returncode']) is int and g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def original():
    from tools.E1096_technical_preservation import check
    assert check()
def verify_map(pins):
    assert type(pins) is dict and pins
    for p,h in pins.items():assert type(p) is str and type(h) is str and re.fullmatch('[0-9a-f]{64}',h) and sha(p)==h,p
    original();return True
def verify(manifest=FREEZE,owned_pins=None,owned_capsule=None):
    global LAST_GATE
    assert manifest in [FREEZE,OWNED] and (manifest==OWNED or owned_pins is None and owned_capsule is None);assert verify_map(read(manifest)['bindings'] if owned_pins is None else owned_pins)
    profile=read(PROFILE)['profile'];LAST_GATE=gate(profile,'ORDINARY_HTML','use_default',lambda:True,cap=owned_capsule);assert LAST_GATE['gate_pass'] is True;return True
def permit():
    verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1099_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
def after(p):
    d=read(p['capture_receipt']);assert d['raw_path']==p['raw'] and d['original_path']==p['original'] and sha(p['raw'])==d['raw_SHA256'] and sha(p['original'])==d['original_SHA256'] and local(p['raw']).stat().st_size==d['raw_bytes'] and local(p['original']).stat().st_size==d['original_bytes'];return d
def inputs():
    permit();g=guard('OP_E1099_capture_receipt_v1');d=after(read(SPEC));assert d['creator_pid']==g['worker_pid'] and d['intent_SHA256']==sha(BASE+'/tool_intent.json')
def validate(p,owned):
    s=read(SPEC);assert type(p) is dict and set(p)==set(s) and type(owned) is bool
    for k in s:
        if k not in ['raw','original','capture_receipt']:assert type(p[k]) is type(s[k]) and canonical(p[k])==canonical(s[k])
    for k in ['raw','original','capture_receipt']:
        assert type(p[k]) is str
        if owned:assert local(p[k]).is_relative_to(local(BASE+'/qualification'))
    if not owned:assert p==s
    after(p)
def storage():
    paths=set()
    for folder,pat in [('tools','*E1099*'),('data/metadata','E1099*'),('experiments','E1099*'),('reports','E1099*'),('results/E1099','*'),('logs/storage_resume_2026_10_03','OP_E1099*')]:paths.update(p for p in (R/folder).rglob(pat) if p.is_file())
    n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
