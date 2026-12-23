from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import sys,time,hashlib,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
r=load('data/metadata/E729_preregistration.json');verify_bindings(r['bindings']);verify_bindings(load('data/metadata/E729_code_freeze.json')['bindings'])
out=Path('results/E729/v1');raw=Path('data/raw/external_methods/E729');base=Path('literature/raw/E729')/r['commit']
assert not out.exists() and not raw.exists() and not base.exists();out.mkdir(parents=True);raw.mkdir(parents=True);base.mkdir(parents=True)
records=[];start=time.perf_counter()
for ordinal,entry in enumerate(r['selected'],1):
    assert time.perf_counter()-start<600
    url=f"https://raw.githubusercontent.com/ambuda-org/vidyut/{r['commit']}/{entry['path']}";p=raw/f'{ordinal:02d}_body.bin'
    rec=dict(utc=datetime.now(timezone.utc).isoformat(),url=url,path=entry['path'],GETs=1,redirects=False,qualified=False,error=None)
    try:
        q=Request(url,headers={'User-Agent':'VoynichAI local reproducible source research','Accept':'text/plain','Accept-Encoding':'identity'})
        try:response=build_opener(NoRedirect()).open(q,timeout=45)
        except HTTPError as e:response=e
        with response:
            rec.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()))
            length=response.headers.get('Content-Length');rec['stream']=retain_http_entity(response,p,byte_cap=524288,expected_length=int(length) if length else None)
        assert rec['status']==200 and rec['resolved_url']==url and rec['stream']['complete']
        b=p.read_bytes();b.decode('utf8');assert len(b)==entry['size'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==entry['sha']
        dest=base/entry['path'];assert dest.resolve().is_relative_to(base.resolve());dest.parent.mkdir(parents=True,exist_ok=True);assert not dest.exists();shutil.copyfile(p,dest)
        rec.update(qualified=True,raw_path=p.as_posix(),retained_path=dest.as_posix(),bytes=len(b),sha256=sha(dest),git_blob_sha1=entry['sha'])
    except Exception as e:
        rec['error']=type(e).__name__+': '+str(e);dump(raw/f'{ordinal:02d}_outer_errors.json',exception_graph(e))
        if p.exists():rec.update(raw_path=p.as_posix(),bytes=p.stat().st_size,sha256=sha(p))
    records.append(rec);dump(out/f'{ordinal:02d}_receipt.json',rec)
    if not rec['qualified']:break
summary=dict(utc=datetime.now(timezone.utc).isoformat(),commit=r['commit'],GETs=len(records),all_complete=len(records)==3 and all(c['qualified'] for c in records),source_bytes=sum(c.get('bytes',0) for c in records),static_review_or_execution=False,corpus_used=False,seconds=time.perf_counter()-start)
dump(out/'acquisition_summary.json',summary)
paths=[p.as_posix() for root in [raw,base,out] for p in root.rglob('*') if p.is_file()]
dump(Path('data/metadata/E729_source_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_static_review=True,bindings={p:sha(p) for p in paths}))
print(summary)
if not summary['all_complete']:raise SystemExit(2)
