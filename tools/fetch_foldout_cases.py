import sys,io,time
from pathlib import Path
from urllib.request import Request,urlopen
from datetime import datetime,timezone
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump
freeze=load('data/metadata/E034_mapping_freeze.json');assert sha(freeze['path'])==freeze['sha256'];mapping=load(freeze['path']);out=ROOT/'results/E034/v1/acquisition.json';assert not out.exists();folder=ROOT/'data/images/E034';folder.mkdir(parents=True,exist_ok=True);entries=[];start=time.perf_counter();created=datetime.now(timezone.utc).isoformat()
for m in mapping['mappings']:
 cv=m['canvas'];url=cv['images'][0]['id'];p=folder/(m['slot']+'_original.jpg');assert not p.exists();logs=[];blob=None
 for attempt in range(2):
  log=dict(attempt=attempt+1,started_utc=datetime.now(timezone.utc).isoformat())
  try:
   with urlopen(Request(url,headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=45) as r:blob=r.read(30_000_001);log.update(status=r.status,resolved_url=r.url,content_type=r.headers.get('Content-Type'))
   assert len(blob)<=30_000_000
   with Image.open(io.BytesIO(blob)) as im:assert list(im.size)==[cv['width'],cv['height']];im.verify()
   logs.append(log);break
  except Exception as exc:blob=None;log['error']=repr(exc);logs.append(log)
 e=dict(slot=m['slot'],url=url,attempts=logs)
 if blob is None:e.update(status='failed')
 else:
  p.write_bytes(blob);overview=folder/(m['slot']+'_overview.jpg')
  with Image.open(p) as im:
   crop=im.crop(m['viewing_envelope']);width=800 if m['slot']=='D3' else 1400;size=(width,round(crop.height*width/crop.width));crop.resize(size,Image.Resampling.LANCZOS).save(overview,quality=55)
  e.update(status='acquired',path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=len(blob),dimensions=[cv['width'],cv['height']],overview=overview.relative_to(ROOT).as_posix(),overview_sha256=sha(overview),overview_size=list(size),overview_source_box=m['viewing_envelope'],derivation='Source envelope only; LANCZOS resized, JPEG55 navigation aid. Original full pixels not displayed. Exact crops separate.')
 entries.append(e);dump(ROOT/'results/E034/v1/acquisition_progress.json',entries);print(m['slot'],e['status'],e.get('bytes'),flush=True)
dump(out,dict(created_utc=created,finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start,mapping_sha256=freeze['sha256'],script_sha256=sha('tools/fetch_foldout_cases.py'),images=entries,attribution='Cipher manuscript (Voynich manuscript), Beinecke MS408, Yale University Library. Local research cache; not CC0.'))
