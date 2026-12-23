from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
import sys,time
sys.path.insert(0,str(Path.cwd()))
from PIL import Image,UnidentifiedImageError
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E381_preregistration.json');verify_bindings(reg['bindings'])
R=Path('results/E381');assert not R.exists();R.mkdir()
target=Path(reg['target_path']);target.parent.mkdir(parents=True,exist_ok=True);assert not target.exists()
start=time.perf_counter();r=dict(requested_url=reg['advertised_url'],started_utc=datetime.now(timezone.utc).isoformat(),requests=1,views=0,verified_TLS=True,retries=0,success=False)
try:
    try:response=urlopen(Request(reg['advertised_url'],headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=reg['timeout_seconds'])
    except HTTPError as e:response=e
    with response:
        r.update(status=response.status,final_url=response.url,content_type=response.headers.get_content_type())
        with target.open('xb') as f:
            remaining=reg['max_bytes']+1
            while remaining:
                assert time.perf_counter()-start<=reg['timeout_seconds']
                b=response.read(min(65536,remaining))
                if not b:break
                f.write(b);remaining-=len(b)
    r.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),body_within_cap=target.stat().st_size<=reg['max_bytes'])
    if r['status']==200 and r['body_within_cap'] and r['content_type']=='image/jpeg':
        with Image.open(target) as im:assert im.format=='JPEG';im.verify()
        with Image.open(target) as im:r.update(actual_size=list(im.size),pixels=im.width*im.height,actual_format=im.format)
        r['success']=True
except (URLError,TimeoutError,ValueError,AssertionError,UnidentifiedImageError) as e:
    r.update(error_type=type(e).__name__,error=str(e))
    if target.exists():r.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),partial_or_unverified_body_retained=True)
except OSError:raise
r.update(seconds=time.perf_counter()-start,finished_utc=datetime.now(timezone.utc).isoformat())
dump(R/'acquisition_receipt.json',r);dump(R/'predictions.json',dict(A1='PENDING_RETENTION',A2='PASS' if r['success'] else 'FAIL',A3='PASS' if r['success'] and r['pixels']>=reg['min_additional_pixels'] else 'FAIL',content_readability='UNKNOWN',original_master_resolution='UNKNOWN'))
print({k:r.get(k) for k in ('status','success','bytes','actual_size')})
