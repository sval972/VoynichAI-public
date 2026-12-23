from pathlib import Path
from datetime import datetime, timezone
import sys, time, urllib.request, urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/LR037_scope_registration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
prior=load('literature/raw/LR037/ordinary_request1.json')
assert prior['status']==200 and sha(prior['path'])==prior['sha256']
assert b'https://www.persee.fr/doc/bec_0373-6237_1897_num_58_1_447898?pageId=T1_254' in Path(prior['path']).read_bytes()
url='https://www.persee.fr/doc/bec_0373-6237_1897_num_58_1_447898?pageId=T1_254'
out=Path('literature/raw/LR037');bodypath=out/'persee_page254_html.body';receipt=out/'ordinary_request2.json'
assert not bodypath.exists() and not receipt.exists()
r=dict(request_index=2,requested_url=url,observed_public_next_link_source=prior['path'],started_utc=datetime.now(timezone.utc).isoformat(),TLS_verification_enabled=True,TLS_verification_succeeded=False,no_retry=True,scope_sha256=sha('data/metadata/LR037_scope_registration.json'),not_mask_or_captcha_bypass=True)
start=time.perf_counter()
try:
    try: response=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded public-source retention'}),timeout=90)
    except urllib.error.HTTPError as e: response=e
    with response:
        r.update(status=response.status,headers=dict(response.headers),resolved_url=response.geturl(),TLS_verification_succeeded=True)
        body=response.read(reg['max_body_bytes']+1)
    bodypath.write_bytes(body)
    r.update(path=bodypath.as_posix(),bytes=len(body),sha256=sha(bodypath),entire_returned_body_within_cap=len(body)<=reg['max_body_bytes'],successful_HTML_candidate=response.status==200 and b'<html' in body.lower())
except (urllib.error.URLError,TimeoutError) as e: r.update(remote_failure_type=type(e).__name__,remote_failure=str(e),no_body_received=True)
r.update(finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start)
dump(receipt,r);print({k:v for k,v in r.items() if k!='headers'})
