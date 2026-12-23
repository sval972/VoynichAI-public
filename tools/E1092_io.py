from tools.E896_common import R,local,read,write,sha,now
from tools import E1087_io as prior
from tools.E1087_runtime import gate,context
import json,re
BASE='results/E1092/v1';SPEC='data/metadata/E1092_input_spec.json';REG='data/metadata/E1092_preregistration.json';FREEZE='data/metadata/E1092_code_freeze.json';OWNED_MANIFEST='data/metadata/E1092_owned_qualification_manifest.json'
guard=prior.guard;env=prior.env
def owned(p):
    q=local(p);assert q.is_relative_to(local(BASE+'/qualification'));return q
def verify_map(pins):
    assert type(pins)is dict and pins
    for p,h in pins.items():
        assert type(p)is str and type(h)is str and re.fullmatch('[0-9a-f]{64}',h)and sha(p)==h,p
    assert prior.preserved();return True
def bindings(manifest):
    assert manifest in [FREEZE,OWNED_MANIFEST];return verify_map(read(manifest)['bindings'])
def runtime_capsule(name):return read('data/metadata/E1087_code_freeze.json')['context_capsules'][name]
def verify(manifest=FREEZE):
    assert bindings(manifest)and gate(runtime_capsule(context()),context());return True
def valid_text(text):
    assert type(text)is str and text.strip()and text.encode('utf8','strict');return True
def storage():
    paths=set()
    for d,g in [('tools','*E1092*'),('data/metadata','E1092*'),('experiments','E1092*'),('reports','E1092*'),('results/E1092','*'),('logs/storage_resume_2026_10_03','OP_E1092*')]:paths.update(p for p in(R/d).rglob(g)if p.is_file())
    n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
def public(a):return dict(P0=a['P0'],status=a['status'],usable_whole_text_window=a['usable'],physical_PDF_page=3,page_count=a['page_count'],witnesses=a['witnesses'],source_SHA256=read(SPEC)['source_SHA256'],document_identity='UNVERIFIED_NOT_ASSESSED_HERE',physical_text_completeness='NOT_VERIFIED',semantic_observers=1,new_source_GETs=0,image_views=0,printed_labels_are_not_physical_offsets=True)
def render(a,s=None):
    s=s or read(SPEC);payload=json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii');raw=b'E1092 COMPLETE PHYSICAL PDF PAGE 3 TEXT WITNESSES\n'+payload+b'\nEND E1092 WHOLE WINDOW. Composition evidence only; no identity recovery or physical/Voynich reading.\n'
    return raw if len(payload)<=s['summary_payload_cap']and len(raw)<=s['view_cap']else None
def exact_return(ret,raw):
    from tools.E1085_io import exact_return as match
    return match(ret,raw)
