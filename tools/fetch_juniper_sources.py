from pathlib import Path
from urllib.request import Request,urlopen
from datetime import datetime,timezone
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha,load
assert len(load('results/E120/v1/web_records.json'))==5
OUT=Path('data/raw/E120_sources');OUT.mkdir(parents=True,exist_ok=True);operations=[]
base='https://najafdesertlibrary.com/book/%D8%A7%D9%84%D8%AC%D8%A7%D9%85%D8%B9-%D9%84%D9%85%D9%81%D8%B1%D8%AF%D8%A7%D8%AA-%D8%A7%D9%84%D8%A3%D8%AF%D9%88%D9%8A%D8%A9-%D9%88%D8%A7%D9%84%D8%A3%D8%BA%D8%B0%D9%8A%D8%A9/v/3/p/164'
items=[('arabic_entry.html',base,4*1024*1024),('hebrew_verse.html','https://www.sefaria.org/Jeremiah.17.6',8*1024*1024),('bdb_6199.html','https://biblehub.com/bdb/6199.htm',4*1024*1024),('ibn_baytar_v3.pdf','https://upload.wikimedia.org/wikisource/ar/b/bd/%D8%A7%D9%84%D8%AC%D8%A7%D9%85%D8%B9_%D9%84%D9%85%D9%81%D8%B1%D8%AF%D8%A7%D8%AA_%D8%A7%D9%84%D8%A3%D8%AF%D9%88%D9%8A%D8%A9_%D9%88%D8%A7%D9%84%D8%A3%D8%BA%D8%B0%D9%8A%D8%A93.pdf?utm_campaign=index&utm_content=original&utm_source=ar.wikisource.org',80*1024*1024)]
for name,url,cap in items:
 rec=dict(url=url,target=(OUT/name).as_posix(),retrieved_utc=datetime.now(timezone.utc).isoformat())
 try:
  with urlopen(Request(url,headers={'User-Agent':'VoynichAI research source preservation'}),timeout=35) as rr:
   b=rr.read(cap+1);assert len(b)<=cap;rec.update(status=rr.status,final_url=rr.url,headers={k:rr.headers[k] for k in ['Content-Type','Content-Length','Last-Modified','ETag'] if k in rr.headers});assert not (OUT/name).exists();(OUT/name).write_bytes(b);rec.update(bytes=len(b),sha256=sha(OUT/name),outcome='saved')
 except Exception as e:rec.update(outcome='failed',error=str(e))
 operations.append(rec);dump(Path('results/E120/v1/downloads.json'),operations);print(name,rec['outcome'],rec.get('bytes'),rec.get('error'),flush=True)
