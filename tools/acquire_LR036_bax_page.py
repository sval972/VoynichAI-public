from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,urllib.error,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/LR036_scope_registration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
O=Path('literature/raw/LR036'); target=O/'bax_fontana_page.body'; receipt=O/'ordinary_request2.json'; assert not target.exists() and not receipt.exists()
url='https://stephenbax.net/?p=1198'
r=dict(request_index=2,requested_url=url,started_utc=datetime.now(timezone.utc).isoformat(),TLS_verification_enabled=True,TLS_verification_succeeded=False,no_retry=True,scope_sha256=sha('data/metadata/LR036_scope_registration.json')); start=time.perf_counter()
try:
    try: response=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded research source retention'}),timeout=60)
    except urllib.error.HTTPError as e: response=e
    with response:
        r.update(status=response.status,headers=dict(response.headers),resolved_url=response.geturl(),TLS_verification_succeeded=True); body=response.read(reg['max_body_bytes']+1)
    target.write_bytes(body); r.update(path=target.as_posix(),bytes=len(body),sha256=sha(target),entire_returned_body_within_cap=len(body)<=reg['max_body_bytes'],successful_HTML_candidate=response.status==200 and b'<html' in body.lower())
except (urllib.error.URLError,TimeoutError) as e: r.update(remote_failure_type=type(e).__name__,remote_failure=str(e),no_body_received=True)
r.update(finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start); dump(receipt,r); print({k:v for k,v in r.items() if k!='headers'})
