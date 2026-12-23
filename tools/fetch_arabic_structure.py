from pathlib import Path
from datetime import datetime,timezone
import urllib.request,urllib.error,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
Path('results/E111/v1').mkdir(parents=True,exist_ok=True)
out=Path('data/raw/E111_sources');out.mkdir(parents=True,exist_ok=True);rows=[]
for name,url,origin in [('canon_current.xml','https://www.arabic-latin-corpus.philosophie.uni-wuerzburg.de/text/Avic_Canon_ar.xml','retained primary identity HTML direct XML link'),('canon_legacy.response','https://www.arabic-latin-corpus.philosophie.uni-wuerzburg.de/text/The_Canon_of_Medicine_ar.xml','pinned OpenITI source header URL')]:
 p=out/name;assert not p.exists();r=dict(url=url,origin=origin,started_utc=datetime.now(timezone.utc).isoformat(),path=p.as_posix())
 try:
  try:resp=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI local research source audit'}),timeout=45)
  except urllib.error.HTTPError as e:resp=e
  with resp:
   b=resp.read(25*1024**2+1);assert len(b)<=25*1024**2;p.write_bytes(b);r.update(status=resp.status,final_url=resp.url,content_type=resp.headers.get('Content-Type'),bytes=len(b),sha256=sha(p))
 except Exception as e:r['error']=str(e)
 r['finished_utc']=datetime.now(timezone.utc).isoformat();rows.append(r);print(name,r.get('status'),r.get('bytes'),r.get('error'),flush=True)
dump(Path('results/E111/v1/downloads.json'),rows)
