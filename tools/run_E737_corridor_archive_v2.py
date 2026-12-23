from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import sys,hashlib,zipfile,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
from src.corpus.zip_header_inventory_v2 import inventory_headers,select_documents
from tests.test_zip_header_inventory_v2 import TestZipHeaderInventory
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
reg=load('data/metadata/E737_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E737_code_freeze_v2.json')['bindings'])
out=Path('results/E737/v2');raw=Path('data/raw/external_methods/E737/v2');assert not out.exists() and not raw.exists();out.mkdir(parents=True);raw.mkdir(parents=True)
s=io.StringIO();r=unittest.TextTestRunner(stream=s,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestZipHeaderInventory));dump(out/'scientific_tests.json',dict(all_complete=r.wasSuccessful(),tests=r.testsRun,output=s.getvalue()));assert r.wasSuccessful()
p=raw/'response_body.bin';receipt=dict(utc=datetime.now(timezone.utc).isoformat(),url=reg['url'],get_attempts=1,redirects_allowed=False,member_content_reads=0,qualified=False)
try:
    req=Request(reg['url'],headers={'User-Agent':'VoynichAI local reproducible research','Accept-Encoding':'identity','Accept':'application/zip'})
    try:response=build_opener(NoRedirect()).open(req,timeout=60)
    except HTTPError as error:response=error
    with response:
        length=response.headers.get('Content-Length');receipt.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()))
        receipt['stream']=retain_http_entity(response,p,byte_cap=8388608,expected_length=int(length) if length is not None else None)
    assert receipt['status']==200 and receipt['resolved_url']==reg['url'] and receipt['stream']['complete']
    body=p.read_bytes();digest=hashlib.md5(body).hexdigest();receipt.update(body_bytes=len(body),sha256=sha(p),md5=digest);assert digest==reg['published_md5']
    with zipfile.ZipFile(p) as z:rows=inventory_headers(z)
    selected=select_documents(rows);dump(out/'header_inventory.json',dict(entries=rows,total_declared_bytes=sum(r['uncompressed_size'] for r in rows),member_content_reads=0,crc_values='ADVERTISED_CENTRAL_DIRECTORY_ONLY_NOT_REPLAYED'))
    dump(out/'documentation_selection.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_any_member_content_read=True,selected=selected,selection_complete=True,no_substitution=True))
    receipt.update(qualified=True,P1='PASS',P2='PASS',P3='PASS' if selected else 'NOT_READY_NO_DOCUMENT',entries=len(rows))
except Exception as error:
    receipt.update(error=type(error).__name__+': '+str(error));dump(raw/'outer_errors.json',exception_graph(error))
    if p.exists():receipt.update(body_bytes=p.stat().st_size,sha256=sha(p))
dump(out/'acquisition_receipt.json',receipt)
paths=[q.as_posix() for root in [raw,out] for q in root.rglob('*') if q.is_file()];dump(Path('data/metadata/E737_output_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_documentation_member_reads=True,bindings={q:sha(q) for q in paths}))
print({k:v for k,v in receipt.items() if k not in ('headers','stream')})
if not receipt['qualified']:raise SystemExit(2)
