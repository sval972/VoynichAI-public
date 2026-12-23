from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/LR038_scope_registration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
url='https://fr.wikisource.org/wiki/Livre%3ABiblioth%C3%A8que_de_l%E2%80%99%C3%89cole_des_chartes_-_1897_-_tome_58.djvu'
assert 'tome_58.djvu' in Path('literature/raw/LR037_web_call1.json').read_text(encoding='utf-8')
out=Path('literature/raw/LR038');out.mkdir(exist_ok=True)
bodypath=out/'wikisource_volume_index.body';receipt=out/'metadata_request1.json';assert not bodypath.exists() and not receipt.exists()
r=dict(request_index=1,role='independent_index_metadata',requested_url=url,started_utc=datetime.now(timezone.utc).isoformat(),TLS_verification_enabled=True,TLS_verification_succeeded=False,no_retry=True,scope_sha256=sha('data/metadata/LR038_scope_registration.json'))
start=time.perf_counter()
try:
    try: response=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded public-source provenance research'}),timeout=reg['max_seconds_per_request'])
    except urllib.error.HTTPError as e: response=e
    with response:
        r.update(status=response.status,headers=dict(response.headers),resolved_url=response.geturl(),TLS_verification_succeeded=True)
        body=response.read(reg['max_body_bytes']+1)
    bodypath.write_bytes(body)
    r.update(path=bodypath.as_posix(),bytes=len(body),sha256=sha(bodypath),within_cap=len(body)<=reg['max_body_bytes'],successful_HTML_candidate=response.status==200 and b'<html' in body.lower())
except (urllib.error.URLError,TimeoutError) as e: r.update(remote_failure_type=type(e).__name__,remote_failure=str(e),no_body_received=True)
r.update(finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start);dump(receipt,r);print({k:v for k,v in r.items() if k!='headers'})
