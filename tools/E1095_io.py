from pathlib import Path
import os,hashlib,re
from tools.E896_common import R,local,sha,now,write
from tools.E844_io import read
from tools.E1087_runtime import context,gate
BASE='results/E1095/v1';SPEC='data/metadata/E1095_input_spec.json';REG='data/metadata/E1095_preregistration.json';FREEZE='data/metadata/E1095_code_freeze.json';OWNED='data/metadata/E1095_owned_parser_manifest_v1.json';NETWORK='data/metadata/E1095_owned_network_preflight_manifest_v2.json'
def guard(tag):
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert type(g['worker_returncode']) is int and g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def preserved():
    from tools.E1092_partial_preservation import check
    assert check();return True
def verify_map(pins):
    assert type(pins) is dict and pins
    for p,h in pins.items():assert type(p) is str and type(h) is str and re.fullmatch('[0-9a-f]{64}',h) and sha(p)==h,p
    assert preserved();return True
def runtime():
    from tools.E1084_io import runtime as inherited
    import html,html.parser,html.entities,_markupbase,encodings.latin_1
    records={x['path']:x['sha256'] for x in inherited()}
    records.update({x['path']:x['sha256'] for x in read('data/metadata/E1087_code_freeze.json')['context_capsules']['controller']['records']})
    for m in [html,html.parser,html.entities,_markupbase,encodings.latin_1]:
        p=Path(m.__file__).resolve().as_posix();records[p]=hashlib.sha256(Path(p).read_bytes()).hexdigest()
    return [dict(path=p,sha256=h) for p,h in sorted(records.items())]
def verify(manifest=FREEZE,owned_pins=None,owned_runtime=None,owned_capsule=None):
    assert manifest in [FREEZE,OWNED,NETWORK] and (manifest!=FREEZE or owned_pins is None and owned_runtime is None and owned_capsule is None)
    m=read(manifest);assert verify_map(m['bindings'] if owned_pins is None else owned_pins) and context()=='controller'
    cap=read('data/metadata/E1087_code_freeze.json')['context_capsules']['controller'] if owned_capsule is None else owned_capsule
    assert gate(cap,'controller') and runtime()==(m['runtime_files'] if owned_runtime is None else owned_runtime);return True
def env():
    e=dict(os.environ);e.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(R/'tmp'),TMP=str(R/'tmp'),XDG_CACHE_HOME=str(R/'cache'));return e
def public(a):
    p=a['projection']
    return dict(P0=a['P0'],status=a['status'],primary=a['primary'],complete_ledgers_identical=a['complete_ledgers_identical'],metadata=None if p is None else p['summary'],navigation_only=True,relative_references_unresolved=True,linked_document_unopened=True,byte_projection='LATIN1_BYTE_VIEW_FOR_ASCII_HTML_GRAMMAR_ONLY',non_ASCII_document_text='UNASSESSED_NOT_UNICODE_DECODED')
def render(a):
    import json
    s=read(SPEC);payload=json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii');assert len(payload)<=s['summary_payload_cap']
    raw=b'E1095 EXACT CANDIDATE HTML / ASCII LINK METADATA ONLY.\n'+payload+b'\nNo linked document, annotation, data or Voynich meaning admitted.\n';assert len(raw)<=s['view_cap'];return raw
def exact_return(ret,raw):
    assert type(ret) is dict and type(ret.get('exit_code')) is int and ret['exit_code']==0 and ret.get('session_id') is None and type(ret.get('output')) is str and ret['output'].encode('ascii')==raw;return True
def storage():
    paths=set()
    for folder,pattern in [('tools','*E1095*'),('data/metadata','E1095*'),('experiments','E1095*'),('reports','E1095*'),('results/E1095','*'),('data/raw/external_documentation/E1095','*'),('logs/storage_resume_2026_10_03','OP_E1095*')]:paths.update(p for p in (R/folder).rglob(pattern) if p.is_file())
    n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];return n
