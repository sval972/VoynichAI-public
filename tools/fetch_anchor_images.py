from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
import sys,time
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E124_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['inputs'].items():assert sha(p)==h
OUT=Path('data/images/E124');assert not OUT.exists();(OUT/'originals').mkdir(parents=True);(OUT/'previews').mkdir();R=Path('results/E124/v1');R.mkdir(parents=True);records=[]
for s in reg['selected']:
 url=s['canvas']['images'][0]['id'];p=OUT/'originals'/(s['page']+'.jpg');r=dict(page=s['page'],canvas_id=s['canvas']['canvas_id'],label=s['canvas']['label'],url=url,started_utc=datetime.now(timezone.utc).isoformat(),split=s['split'],provider=reg['provider'],rights=reg['rights'])
 try:
  with urlopen(Request(url,headers={'User-Agent':'VoynichAI source preservation'}),timeout=30) as rr:
   b=rr.read(reg['bounds']['per_image_bytes']+1);assert len(b)<=reg['bounds']['per_image_bytes'];assert rr.headers.get('Content-Type','').startswith('image/');p.write_bytes(b);r.update(status=rr.status,resolved_url=rr.url,content_type=rr.headers.get('Content-Type'),path=p.as_posix(),bytes=len(b),sha256=sha(p))
  image=Image.open(p);r.update(dimensions=list(image.size),mode=image.mode);preview=OUT/'previews'/(s['page']+'_1000.png');image.resize((1000,round(image.height*1000/image.width)),Image.Resampling.LANCZOS).save(preview);r.update(outcome='saved',preview=preview.as_posix(),preview_sha256=sha(preview),preview_derivation='Whole page resized to width1000 LANCZOS, lossless PNG; overview only, not original-pixel evidence.')
 except Exception as e:r.update(outcome='failed',error=str(e))
 records.append(r);dump(R/'acquisition.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),fetcher_sha256=sha(__file__),images=records));print(s['page'],r['outcome'],r.get('dimensions'),r.get('bytes'),r.get('error'),flush=True)

