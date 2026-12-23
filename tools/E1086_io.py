from tools.E896_common import R,local,sha,now,write
from tools.E844_io import read
from tools import E1085_io as prior
import json,os
BASE='results/E1086/v1';SPEC='data/metadata/E1086_input_spec.json';REG='data/metadata/E1086_preregistration.json';FREEZE='data/metadata/E1086_code_freeze.json'
guard=prior.guard;env=prior.env
def runtime():return prior.decoder_runtime()
def verify():
    for name in [REG,FREEZE]:
        for p,h in read(name)['bindings'].items():assert sha(p)==h,p
    from tools.E1074_partial_preservation import check
    from tools.OP012_io import no_partial_backfill
    assert check()and no_partial_backfill()and runtime()==read(FREEZE)['runtime_files']
def storage():
    paths=set()
    for d,g in [('tools','*E1086*'),('data/metadata','E1086*'),('experiments','E1086*'),('reports','E1086*'),('results/E1086','*'),('logs/storage_resume_2026_10_03','OP_E1086*')]:paths.update(p for p in(R/d).rglob(g)if p.is_file())
    n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
def valid_text(text):
    assert type(text)is str and text.strip()and text.encode('utf8','strict');return True
def public(a):return dict(P0=a['P0'],status=a['status'],usable_whole_text_window=a['usable'],physical_PDF_page=1,page_count=a['page_count'],witnesses=a['witnesses'],source_SHA256=read(SPEC)['source_SHA256'],document_identity='UNASSESSED',physical_text_completeness='NOT_VERIFIED',semantic_observers=1,new_source_GETs=0,image_views=0)
def render(a,s=None):
    s=s or read(SPEC);payload=json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii')
    raw=b'E1086 COMPLETE PHYSICAL PDF PAGE 1 TEXT WITNESSES\n'+payload+b'\nEND E1086 WHOLE WINDOW. Separate readers; no physical or Voynich interpretation established.\n'
    if len(payload)>s['summary_payload_cap']or len(raw)>s['view_cap']:return None
    return raw
def exact_return(ret,raw):return prior.exact_return(ret,raw)
