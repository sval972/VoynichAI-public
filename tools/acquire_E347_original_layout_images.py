from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from PIL import Image
import sys,time,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
T=time.perf_counter();reg=load('data/metadata/E347_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
O=Path('data/images/E347');R=Path('results/E347/v1');assert not O.exists() and not R.exists();O.mkdir(parents=True);R.mkdir(parents=True);attempts=[]
for i,item in enumerate(reg['selected']):
 page=item['page'];c=item['canvas'];url=c['images'][0]['id'];assert url.startswith('https://collections.library.yale.edu/iiif/2/') and url.endswith('/full/full/0/default.jpg');target=O/(page+'_original.jpg');assert not target.exists();record=dict(page=page,attempt_index=i+1,requested_url=url,started_utc=datetime.now(timezone.utc).isoformat(),verified_TLS=True,no_retry_or_source_replacement=True)
 try:
  with urlopen(Request(url,headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=90) as response:
   record.update(status=response.status,headers=dict(response.headers),resolved_url=response.url)
   with target.open('xb') as f:
    remaining=reg['perimage_bytes_cap']+1
    while remaining:
     block=response.read(min(65536,remaining))
     if not block:break
     f.write(block);remaining-=len(block)
   record.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),retained_entire_body_within_cap=target.stat().st_size<=reg['perimage_bytes_cap'])
   assert record['retained_entire_body_within_cap'],'image body cap exceeded: cap+1 prefix retained, not decoded'
   assert response.status==200 and response.headers.get('Content-Type','').split(';')[0]=='image/jpeg'
  with Image.open(target) as im:record['dimensions']=list(im.size);record['format']=im.format;im.verify()
  assert record['dimensions']==[c['width'],c['height']] and record['format']=='JPEG';record.update(success=True,canvas_id=c['canvas_id'],exact_manifest_label=c['label'],split='train',provider=reg['provider'],rights=reg['rights'],attribution='Cipher manuscript (Voynich manuscript), Beinecke MS408, Yale University Library; original source rights retained, no redistribution license inferred.')
 except Exception as exc:
  record.update(success=False,error_type=type(exc).__name__,error=str(exc))
  if target.exists():record.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),retained_partial_or_unverified_source=True)
  attempts.append(record);dump(R/'acquisition_attempts.json',attempts);dump(R/'acquisition_failure.json',dict(failed_page=page,no_retry=True,no_pixel_view_or_annotation=True));raise
 record['finished_utc']=datetime.now(timezone.utc).isoformat();attempts.append(record);dump(R/'acquisition_attempts.json',attempts);print(dict(page=page,bytes=record['bytes'],dimensions=record['dimensions']),flush=True)
dump(R/'acquisition_summary.json',dict(status='two_original_images_retained_unviewed',images=2,requests=2,bytes=sum(r['bytes'] for r in attempts),seconds=time.perf_counter()-T,no_native_word_locus_lookup=True,no_pixels_viewed_yet=True,preregistration_sha256=sha('data/metadata/E347_preregistration.json')))
