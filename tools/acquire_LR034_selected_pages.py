"""Two frozen whole-page JPEG candidates; no retry, no cropping or extra pages."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from datetime import datetime, timezone
import sys, time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load, dump, sha

selection=load('data/metadata/LR034_scope_registration.json')
for p,h in selection['bindings'].items(): assert sha(p)==h,p
amend=selection
for index,s in enumerate(selection['selected'],1):
    assert index<=amend['max_ordinary_requests']
    target=Path(s['target_path']); target.parent.mkdir(parents=True,exist_ok=True); receipt=target.parent/('ordinary_request'+str(index)+'.json')
    assert not target.exists() and not receipt.exists()
    start=time.perf_counter()
    r=dict(request_index=index,requested_url=s['image_url'],selection_sha256=sha('data/metadata/LR034_scope_registration.json'),canvas_id=s['canvas_id'],started_utc=datetime.now(timezone.utc).isoformat(),verified_TLS=True,no_retry=True,no_native_access=True)
    try:
        try: response=urlopen(Request(s['image_url'],headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=60)
        except HTTPError as exc: response=exc
        with response:
            r.update(status=response.status,headers=dict(response.headers),resolved_url=response.url)
            with target.open('xb') as f:
                remaining=amend['max_image_bytes']+1
                while remaining:
                    block=response.read(min(65536,remaining))
                    if not block: break
                    f.write(block); remaining-=len(block)
            r.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),entire_returned_body_within_cap=target.stat().st_size<=amend['max_image_bytes'])
            with target.open('rb') as f: r['JPEG_header']=f.read(3)==b'\xff\xd8\xff'
            r['successful_JPEG_candidate']=response.status==200 and r['entire_returned_body_within_cap'] and r['JPEG_header']
    except Exception as exc:
        r.update(successful_JPEG_candidate=False,error_type=type(exc).__name__,error=str(exc))
        if target.exists(): r.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),retained_partial_or_unverified_body=True)
    r.update(finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start)
    dump(receipt,r); print({k:r.get(k) for k in ('request_index','status','bytes','successful_JPEG_candidate','error')},flush=True)
