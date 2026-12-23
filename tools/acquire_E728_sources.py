from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import sys,time,json,re,hashlib,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.http_entity_retention import retain_http_entity,exception_graph

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

reg=load('data/metadata/E728_preregistration.json')
verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E728_code_freeze.json')['bindings'])
out=Path('results/E728/v1');raw=Path('data/raw/external_methods/E728')
assert not out.exists() and not raw.exists();out.mkdir(parents=True);raw.mkdir(parents=True)
records=[];start=time.perf_counter()

def get(url,cap,role):
    assert len(records)<14 and time.perf_counter()-start<600
    ordinal=len(records)+1;p=raw/f'{ordinal:02d}_body.bin'
    receipt=dict(ordinal=ordinal,utc=datetime.now(timezone.utc).isoformat(),url=url,role=role,get_attempts=1,redirects_allowed=False,errors=[],qualified=False)
    records.append(receipt)
    try:
        q=Request(url,headers={'User-Agent':'VoynichAI local reproducible source research','Accept':'application/vnd.github+json' if role.startswith('METADATA') else 'text/plain','Accept-Encoding':'identity'})
        try:response=build_opener(NoRedirect()).open(q,timeout=45)
        except HTTPError as error:response=error
        with response:
            length=response.headers.get('Content-Length');length=int(length) if length is not None else None
            receipt.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()))
            receipt['stream']=retain_http_entity(response,p,byte_cap=cap,expected_length=length)
        assert receipt['status']==200 and receipt['resolved_url']==url and receipt['stream']['complete']
        body=p.read_bytes();body.decode('utf8');receipt.update(qualified=True,body_path=p.as_posix(),body_bytes=len(body),sha256=sha(p))
    except Exception as error:
        receipt['errors'].append(type(error).__name__+': '+str(error));g=raw/f'{ordinal:02d}_outer_errors.json';dump(g,exception_graph(error));receipt['outer_error_graph']=g.as_posix()
        if p.exists():receipt.update(body_path=p.as_posix(),body_bytes=p.stat().st_size,sha256=sha(p))
    dump(out/f'{ordinal:02d}_receipt.json',receipt)
    if not receipt['qualified']:raise RuntimeError('Source admission stopped: '+role)
    return body,p

admitted=[];missing=[];selected=[];commit=None;tree_sha=None;error=None
try:
    body,commit_path=get('https://api.github.com/repos/ambuda-org/vidyut/commits/main',1048576,'METADATA_COMMIT')
    meta=json.loads(body);commit=meta['sha'];tree_sha=meta['commit']['tree']['sha']
    assert re.fullmatch('[0-9a-f]{40}',commit) and re.fullmatch('[0-9a-f]{40}',tree_sha)
    dump(Path('data/metadata/E728_commit_identity_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),commit=commit,tree_sha=tree_sha,metadata_path=commit_path.as_posix(),metadata_sha256=sha(commit_path),before_tree_and_file_GETs=True))
    body,tree_path=get(f'https://api.github.com/repos/ambuda-org/vidyut/git/trees/{tree_sha}?recursive=1',8388608,'METADATA_TREE')
    tree=json.loads(body);assert tree['sha']==tree_sha and tree.get('truncated') is False
    entries={e['path']:e for e in tree['tree']};assert len(entries)==len(tree['tree'])
    missing=[p for p in reg['required_paths'] if p not in entries]
    assert not missing,('Required source missing',missing)
    licenses=sorted(p for p in entries if str(Path(p).parent).replace('\\','/') in ('.','vidyut-sandhi') and re.fullmatch(r'(LICENSE|COPYING)(\.[^/]+)?',Path(p).name,re.I))[:2]
    for p in reg['required_paths']+licenses:
        e=entries[p];assert e['type']=='blob' and e['mode'] in ('100644','100755') and e['size']<524288
        selected.append(dict(path=p,git_blob_sha1=e['sha'],size=e['size'],mode=e['mode'],license_file=p in licenses))
    dump(Path('data/metadata/E728_file_selection_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),commit=commit,tree_sha=tree_sha,tree_path=tree_path.as_posix(),tree_sha256=sha(tree_path),selected=selected,missing=missing,before_source_file_GETs=True,optional_license_files=licenses))
    base=Path('literature/raw/E728')/commit;assert not base.exists();base.mkdir(parents=True)
    for s in selected:
        body,p=get(f"https://raw.githubusercontent.com/ambuda-org/vidyut/{commit}/{s['path']}",524288,'INERT_SOURCE_FILE')
        blob=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
        assert len(body)==s['size'] and blob==s['git_blob_sha1'],s['path']
        dest=base/s['path'];assert dest.resolve().is_relative_to(base.resolve());dest.parent.mkdir(parents=True,exist_ok=True);assert not dest.exists();shutil.copyfile(p,dest)
        admitted.append(dict(**s,raw_path=p.as_posix(),retained_path=dest.as_posix(),sha256=sha(dest),git_blob_verified=True))
except Exception as e:
    error=type(e).__name__+': '+str(e)
receipt=dict(utc=datetime.now(timezone.utc).isoformat(),complete=error is None and len(admitted)==len(selected),error=error,commit=commit,tree_sha=tree_sha,GETs=len(records),admitted=admitted,missing=missing,source_execution=False,source_body_review=False,corpus_admission=False,seconds=time.perf_counter()-start)
dump(out/'acquisition_summary.json',receipt)
paths=[p.as_posix() for root in [raw,out,Path('literature/raw/E728')] for p in root.rglob('*') if p.is_file()]
dump(Path('data/metadata/E728_source_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_static_body_review=True,bindings={p:sha(p) for p in paths}))
assert sum(Path(p).stat().st_size for p in paths)<67108864
print({k:v for k,v in receipt.items() if k!='admitted'})
if error:raise SystemExit(2)
