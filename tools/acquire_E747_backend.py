from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.parse import urlsplit
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
reg=load('data/metadata/E747_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E747_acquisition_code_freeze.json')['bindings'])
out=Path('results/E747/v1');raw=Path('data/raw/external_methods/E747');assert not out.exists() and not raw.exists();out.mkdir(parents=True);raw.mkdir(parents=True)
receipts=[]
def get(url,filename,cap):
    p=raw/filename;receipt=dict(utc=datetime.now(timezone.utc).isoformat(),url=url,GETs=1,redirects=False,qualified=False)
    try:
        request=Request(url,headers={'User-Agent':'VoynichAI reproducible local research','Accept-Encoding':'identity'})
        try:response=build_opener(NoRedirect()).open(request,timeout=45)
        except HTTPError as e:response=e
        with response:
            receipt.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()));length=response.headers.get('Content-Length');receipt['stream']=retain_http_entity(response,p,byte_cap=cap,expected_length=int(length) if length else None)
        assert receipt['status']==200 and receipt['resolved_url']==url and receipt['stream']['complete'];receipt.update(qualified=True,raw_path=p.as_posix(),bytes=p.stat().st_size,sha256=sha(p))
    except Exception as e:
        receipt['error']=type(e).__name__+': '+str(e);dump(raw/(filename+'.outer_errors.json'),exception_graph(e))
    receipts.append(receipt);dump(out/(str(len(receipts)).zfill(2)+'_receipt.json'),receipt)
    if not receipt['qualified']:raise RuntimeError('Acquisition closed after preserved failure')
    return p
p=get(reg['API_url'],'pypi_metadata.json',2097152);metadata=json.loads(p.read_text(encoding='utf8'));assert metadata['info']['name']=='python-sat' and metadata['info']['version']=='1.9.dev5'
choices=[u for u in metadata['urls'] if u['filename']==reg['wheel_name']];assert len(choices)==1;entry=choices[0];assert entry['digests']['sha256']==reg['wheel_sha256'] and entry['packagetype']=='bdist_wheel' and entry['size']<=8388608
url=entry['url'];parts=urlsplit(url);assert parts.scheme=='https' and parts.hostname=='files.pythonhosted.org' and parts.path.endswith('/'+reg['wheel_name']) and not parts.query and not parts.fragment
p=get(url,reg['wheel_name'],8388608);assert p.stat().st_size==entry['size'] and sha(p)==reg['wheel_sha256'];dump(out/'selected_wheel_metadata.json',entry)
dump(out/'acquisition_summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,GETs=2,bytes=sum(r['bytes'] for r in receipts),wheel_sha256=sha(p),no_import_or_install=True))
paths=[p.as_posix() for root in (raw,out) for p in root.rglob('*') if p.is_file()];dump(Path('data/metadata/E747_source_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_inspection_import=True,bindings={p:sha(p) for p in paths}));print(dict(all_complete=True,GETs=2,wheel_bytes=p.stat().st_size))
