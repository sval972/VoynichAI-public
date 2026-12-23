from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
import sys,math,time
sys.path.insert(0,str(Path.cwd()))
from PIL import Image,UnidentifiedImageError
from tools.run_positional_inventory import load,dump,sha

reg=load('data/metadata/E350_preregistration_v2.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
O=Path('results/E350/v2'); assert not O.exists(); O.mkdir(parents=True)
records=[]
for index,s in enumerate(reg['selected'],1):
    target=Path(s['target_path']); target.parent.mkdir(parents=True,exist_ok=True); assert not target.exists()
    c=s['canvas']; url=c['images'][0]['id']; start=time.perf_counter()
    r=dict(request_index=index,page=s['page'],requested_url=url,started_utc=datetime.now(timezone.utc).isoformat(),verified_TLS=True,no_retry=True,raw_original_not_viewed=True,no_native_words_or_protected_features=True,success=False)
    try:
        try:response=urlopen(Request(url,headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=reg['timeout_seconds'])
        except HTTPError as exc:response=exc
        with response:
            r.update(status=response.status,headers=dict(response.headers),resolved_url=response.url)
            with target.open('xb') as f:
                remaining=reg['max_image_bytes']+1
                while remaining:
                    block=response.read(min(65536,remaining))
                    if not block:break
                    f.write(block);remaining-=len(block)
        r.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),entire_returned_body_within_cap=target.stat().st_size<=reg['max_image_bytes'])
        if r['status']==200 and r['entire_returned_body_within_cap']:
            with Image.open(target) as image:
                assert image.format=='JPEG' and image.size==(c['width'],c['height'])
                w,h=image.size;x0,y0,x1,y1=s['crop_normalized'];box=[math.floor(w*x0),math.floor(h*y0),math.ceil(w*x1),math.ceil(h*y1)]
                display=Path(s['display_path']);assert not display.exists();image.crop(tuple(box)).save(display)
            r.update(success=True,raw_dimensions=[w,h],display_path=display.as_posix(),display_sha256=sha(display),display_box=box,only_frozen_region_rendered=True,visual_ownership_unverified=True)
    except (URLError,TimeoutError,ValueError,AssertionError,UnidentifiedImageError) as exc:
        r.update(error_type=type(exc).__name__,error=str(exc))
        if target.exists():r.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),retained_partial_or_unverified_body=True)
    except OSError:
        # Do not continue acquisition after a filesystem/storage failure.
        raise
    r.update(finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start);records.append(r)
    dump(O/'acquisition_records.json',records);print({k:r.get(k) for k in ('request_index','page','status','bytes','success')},flush=True)
dump(O/'acquisition_summary.json',dict(successful_sources=sum(r['success'] for r in records),ordinary_requests=len(records),total_returned_bytes=sum(r.get('bytes',0) for r in records),no_pixels_viewed_yet=True,no_raw_original_view_authorized=True,only_fixed_central_regions_rendered=True))
