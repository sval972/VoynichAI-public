from pathlib import Path
from urllib.request import Request,urlopen
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
OUT=Path('data/raw/E122_sources');OUT.mkdir(parents=True,exist_ok=True);records=[]
items=[('lane_abhal.html','https://www.arabic-english-dictionary.com/content/02_b/206_bhl',4*1024*1024),('lane_authorities.html','https://www.arabic-english-dictionary.com/authorities',4*1024*1024),('rashi_jeremiah_17_6.html','https://www.sefaria.org/Rashi_on_Jeremiah.17.6',8*1024*1024),('lane_page_0268.pdf','https://www.arabic-english-dictionary.com/assets/pdf/Page_0268.pdf',50*1024*1024)]
for name,url,cap in items:
 rec=dict(url=url,target=(OUT/name).as_posix(),retrieved_utc=datetime.now(timezone.utc).isoformat(),transport='Preservation of already located/opened source; no additional substantive discovery')
 try:
  with urlopen(Request(url,headers={'User-Agent':'VoynichAI documentary research'}),timeout=30) as rr:
   b=rr.read(cap+1);assert len(b)<=cap;assert not (OUT/name).exists();(OUT/name).write_bytes(b)
   rec.update(outcome='saved',status=rr.status,final_url=rr.url,bytes=len(b),sha256=sha(OUT/name),content_type=rr.headers.get('Content-Type'))
 except Exception as e:rec.update(outcome='failed',error=str(e))
 records.append(rec);dump(Path('results/E122/v1/downloads.json'),records);print(name,rec['outcome'],rec.get('bytes'),rec.get('error'),flush=True)

