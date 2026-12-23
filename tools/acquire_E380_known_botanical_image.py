from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
import sys,time
sys.path.insert(0,str(Path.cwd()))
from PIL import Image,UnidentifiedImageError
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E380_preregistration.json');verify_bindings(reg['bindings'])
target=Path(reg['target_path']);target.parent.mkdir(parents=True,exist_ok=True);assert not target.exists()
R=Path('results/E380');assert not R.exists();R.mkdir()
start=time.perf_counter();receipt=dict(requested_url=reg['advertised_url'],started_utc=datetime.now(timezone.utc).isoformat(),verified_TLS=True,no_retry=True,image_requests=1,success=False)
try:
    try:response=urlopen(Request(reg['advertised_url'],headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=reg['timeout_seconds'])
    except HTTPError as exc:response=exc
    with response:
        receipt.update(status=response.status,resolved_url=response.url,content_type=response.headers.get_content_type())
        with target.open('xb') as f:
            remaining=reg['max_image_bytes']+1
            while remaining:
                assert time.perf_counter()-start<=reg['timeout_seconds']
                b=response.read(min(65536,remaining))
                if not b:break
                f.write(b);remaining-=len(b)
    receipt.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),entire_returned_body_within_cap=target.stat().st_size<=reg['max_image_bytes'])
    if receipt['status']==200 and receipt['entire_returned_body_within_cap']:
        with Image.open(target) as im:
            assert im.format=='JPEG';im.verify()
        with Image.open(target) as im:receipt.update(actual_size=list(im.size),actual_format=im.format)
        receipt['success']=True
except (URLError,TimeoutError,ValueError,AssertionError,UnidentifiedImageError) as exc:
    receipt.update(error_type=type(exc).__name__,error=str(exc))
    if target.exists():receipt.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),partial_or_unverified_body_retained=True)
except OSError:raise
receipt.update(seconds=time.perf_counter()-start,finished_utc=datetime.now(timezone.utc).isoformat());dump(R/'acquisition_receipt.json',receipt)
print({k:receipt.get(k) for k in ('status','success','bytes','actual_size')})
