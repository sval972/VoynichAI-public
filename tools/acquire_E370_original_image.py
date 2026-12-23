from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
import sys,time
sys.path.insert(0,str(Path.cwd()))
from PIL import Image,UnidentifiedImageError
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E370_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
s=reg['selected'];target=Path(s['target_path']);target.parent.mkdir(parents=True,exist_ok=True);assert not target.exists()
R=Path('results/E370');R.mkdir(parents=True,exist_ok=True)
start=time.perf_counter();r=dict(page='f76r',requested_url=s['advertised_url'],started_utc=datetime.now(timezone.utc).isoformat(),verified_TLS=True,no_retry=True,success=False)
try:
    try:response=urlopen(Request(s['advertised_url'],headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=reg['timeout_seconds'])
    except HTTPError as exc:response=exc
    with response:
        r.update(status=response.status,headers=dict(response.headers),resolved_url=response.url)
        with target.open('xb') as f:
            remaining=reg['max_image_bytes']+1
            while remaining:
                assert time.perf_counter()-start<=reg['timeout_seconds'],'Total request time cap'
                block=response.read(min(65536,remaining))
                if not block:break
                f.write(block);remaining-=len(block)
    r.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),entire_returned_body_within_cap=target.stat().st_size<=reg['max_image_bytes'])
    if r['status']==200 and r['entire_returned_body_within_cap']:
        with Image.open(target) as im:assert im.format=='JPEG' and list(im.size)==s['expected_size'];r['actual_size']=list(im.size)
        r['success']=True
except (URLError,TimeoutError,ValueError,AssertionError,UnidentifiedImageError) as exc:
    r.update(error_type=type(exc).__name__,error=str(exc))
    if target.exists():r.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),retained_partial_or_unverified_body=True)
except OSError:raise
r.update(seconds=time.perf_counter()-start,finished_utc=datetime.now(timezone.utc).isoformat());dump(R/'acquisition_receipt.json',r);print({k:r.get(k) for k in ('status','bytes','success','actual_size')})
