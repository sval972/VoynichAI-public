from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/LR038_scope_registration.json');sel=load('data/metadata/LR038_selected_article_page_freeze.json')
for source in (reg,sel):
    for p,h in source['bindings'].items():assert sha(p)==h,p
out=Path('literature/raw/LR038');bodypath=out/'Omont_1897_printed254_provider_preview.jpg';receipt=out/'image_request1.json';assert not bodypath.exists() and not receipt.exists()
url=sel['selected_url'];r=dict(request_index=1,role='frozen_original_article_page_preview',requested_url=url,started_utc=datetime.now(timezone.utc).isoformat(),TLS_verification_enabled=True,TLS_verification_succeeded=False,no_retry=True,scope_sha256=sha('data/metadata/LR038_scope_registration.json'),selection_sha256=sha('data/metadata/LR038_selected_article_page_freeze.json'));start=time.perf_counter()
try:
    try:response=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded public historical-article research'}),timeout=reg['max_seconds_per_request'])
    except urllib.error.HTTPError as e:response=e
    with response:
        r.update(status=response.status,headers=dict(response.headers),resolved_url=response.geturl(),TLS_verification_succeeded=True);body=response.read(reg['max_body_bytes']+1)
    bodypath.write_bytes(body);r.update(path=bodypath.as_posix(),bytes=len(body),sha256=sha(bodypath),within_cap=len(body)<=reg['max_body_bytes'])
    if response.status==200 and r['within_cap']:
        with Image.open(bodypath) as im:im.verify()
        with Image.open(bodypath) as im:r.update(format=im.format,size=list(im.size),whole_page_not_crop=True)
except (urllib.error.URLError,TimeoutError) as e:r.update(remote_failure_type=type(e).__name__,remote_failure=str(e),no_body_received=True)
r.update(finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start);dump(receipt,r);print({k:v for k,v in r.items() if k!='headers'})
