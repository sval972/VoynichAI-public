"""Acquire frozen E045 originals and create masked navigation aids."""
import sys,io,time
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump

def main():
 reg=load('data/metadata/E045_case_freeze.json');assert sha(reg['selection'])==reg['sha256'];s=load(reg['selection']);out=ROOT/'results/E045/v1/acquisition.json';assert not out.exists();base=ROOT/'data/images/E045';base.mkdir(parents=True,exist_ok=True);cache={}
 for name in ['results/E033/v1/acquisition.json','results/E034/v1/acquisition.json','data/metadata/image_pilot_manifest.json']:
  for e in load(name)['images']:
   if e.get('status','acquired')=='acquired':cache[e['url']]=dict(path=e.get('path',e.get('local_path')),sha256=e['sha256'])
 entries=[];total=0;start=time.perf_counter();created=datetime.now(timezone.utc).isoformat()
 for page,m in sorted(s['mappings'].items()):
  if m['canvas'] is None:continue
  c=m['canvas'];url=c['images'][0]['id'];e=dict(page=page,url=url,canvas_id=c['canvas_id'],viewing_envelope=m['viewing_envelope'],attempts=[],started_utc=datetime.now(timezone.utc).isoformat())
  try:
   if url in cache:
    old=cache[url];p=ROOT/old['path'];assert sha(p)==old['sha256'];blob=p.read_bytes();e['cache_reused']=True
   else:
    p=base/(page+'_original.jpg');assert not p.exists();blob=None
    for attempt in range(2):
     log=dict(attempt=attempt+1,started_utc=datetime.now(timezone.utc).isoformat())
     try:
      with urlopen(Request(url,headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=45) as response:
       candidate=response.read(30_000_001);log.update(status=response.status,resolved_url=response.url,content_type=response.headers.get('Content-Type'))
      assert len(candidate)<=30_000_000
      with Image.open(io.BytesIO(candidate)) as im:assert list(im.size)==[c['width'],c['height']];im.verify()
      blob=candidate;e['attempts'].append(log);break
     except Exception as exc:log['error']=repr(exc);e['attempts'].append(log)
    if blob is None:raise RuntimeError('Acquisition failed within two attempts')
    p.write_bytes(blob);e['cache_reused']=False
   total+=len(blob);assert total<=360_000_000
   with Image.open(p) as im:
    assert list(im.size)==[c['width'],c['height']];cropped=im.crop(m['viewing_envelope']);width=min(1000,cropped.width);size=(width,round(cropped.height*width/cropped.width));preview=base/(page+'_overview.jpg');assert not preview.exists();cropped.resize(size,Image.Resampling.LANCZOS).save(preview,quality=65)
   e.update(status='acquired',path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=len(blob),dimensions=[c['width'],c['height']],overview=preview.relative_to(ROOT).as_posix(),overview_sha256=sha(preview),overview_size=list(size),derivation='Frozen envelope cropped; LANCZOS resize/JPEG65 navigation aid, not exact-pixel evidence')
  except Exception as exc:e.update(status='failed',error=repr(exc))
  entries.append(e);print(page,e['status'],e.get('bytes'),flush=True);dump(ROOT/'results/E045/v1/acquisition_progress.json',dict(created_utc=created,images=entries))
 dump(out,dict(created_utc=created,finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start,selection_sha256=sha(reg['selection']),case_freeze_sha256=sha('data/metadata/E045_case_freeze.json'),script_sha256=sha('tools/fetch_competing_image_cases.py'),images=entries,total_original_bytes=total,attribution='Cipher manuscript (Voynich manuscript), Beinecke MS408, Yale University Library.',rights='Local research inspection; unchanged E033 rights assessment; not labeled CC0, no external publication.'))
if __name__=='__main__':main()
