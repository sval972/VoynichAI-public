"""Acquire only E033 frozen exact-label training images; preserve all failures."""
import sys,io,time
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump

def main():
 reg=load('data/metadata/E033_case_freeze.json');assert sha(reg['selection'])==reg['sha256'];sel=load(reg['selection']);split=load('data/metadata/folio_split.json')
 out=ROOT/'results/E033/v1/acquisition.json'
 if out.exists():raise FileExistsError(out)
 base=ROOT/'data/images/E033';(base/'originals').mkdir(parents=True,exist_ok=True);(base/'previews').mkdir(exist_ok=True)
 old={e['page']:e for e in load('data/metadata/image_pilot_manifest.json')['images']};entries=[];start=time.perf_counter();created=datetime.now(timezone.utc).isoformat()
 mapped={c['event']['page']:c['canvas'] for c in sel['cases'] if c['mapping_status']=='exact_single_canvas'}
 for page,canvas in sorted(mapped.items()):
  assert [v['split'] for v in split.values() if page in v['pages']]==['train'];body=canvas['images'][0];url=body['id'];entry=dict(page=page,canvas_id=canvas['canvas_id'],label=canvas['label'],url=url,attempts=[],split='train')
  try:
   if page in old:
    p=ROOT/old[page]['local_path'];assert sha(p)==old[page]['sha256'];blob=p.read_bytes();entry['reused_existing_cache']=True
   else:
    p=base/'originals'/(page+'.jpg');assert not p.exists();blob=None
    for attempt in range(2):
     log=dict(attempt=attempt+1,started_utc=datetime.now(timezone.utc).isoformat())
     try:
      with urlopen(Request(url,headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=45) as r:
       blob=r.read(30_000_001);log.update(status=r.status,resolved_url=r.url,content_type=r.headers.get('Content-Type'))
      assert len(blob)<=30_000_000;entry['attempts'].append(log);break
     except Exception as exc:log.update(error=repr(exc));entry['attempts'].append(log);blob=None
    if blob is None:raise RuntimeError('Both acquisition attempts failed')
    with Image.open(io.BytesIO(blob)) as im:assert list(im.size)==[canvas['width'],canvas['height']];im.verify()
    p.write_bytes(blob)
   with Image.open(p) as im:
    assert list(im.size)==[canvas['width'],canvas['height']];preview=base/'previews'/(page+'_1000.jpg');assert not preview.exists()
    size=(1000,round(im.height*1000/im.width));im.resize(size,Image.Resampling.LANCZOS).save(preview,quality=92)
   entry.update(status='acquired',path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=len(blob),dimensions=[canvas['width'],canvas['height']],preview_path=preview.relative_to(ROOT).as_posix(),preview_sha256=sha(preview),preview_size=list(size),preview_derivation='whole page resized to width1000 using LANCZOS, JPEG92; viewing aid, not source-pixel evidence')
  except Exception as exc:entry.update(status='failed',error=repr(exc))
  entries.append(entry);print(page,entry['status'],entry.get('bytes'),flush=True)
  dump(ROOT/'results/E033/v1/acquisition_progress.json',dict(created_utc=created,images=entries))
 result=dict(status='complete_with_failures' if any(e['status']!='acquired' for e in entries) else 'complete',created_utc=created,finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start,case_freeze_sha256=sha('data/metadata/E033_case_freeze.json'),selection_sha256=sha(reg['selection']),script_sha256=sha('tools/fetch_image_cases.py'),images=entries,unmapped_slots=[c['slot'] for c in sel['cases'] if c['mapping_status']!='exact_single_canvas'],attribution='Cipher manuscript (Voynich manuscript), Beinecke MS 408, Yale University Library.',rights='Local research inspection; provider Yale University Library; manifest rights URI absent. Not labeled CC0. See E033 rights note.')
 dump(out,result)
if __name__=='__main__':main()
