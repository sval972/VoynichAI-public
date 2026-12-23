"""Archive bounded bibliographic/abstract responses; preserve access failures."""
from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
O=Path('data/raw/E179_prior_art_leads');assert not O.exists();O.mkdir(parents=True);records=[]
for name,url,scope in [('kuhn_1988','https://aclanthology.org/C88-1071/','primary publisher bibliographic record only'),('grave_cache_2016_v1','https://arxiv.org/abs/1612.04426v1','primary abstract/metadata only; not implementing the continuous cache architecture'),('blackwell_macqueen_1973','https://www.jstor.org/stable/2958020','primary-host bibliographic lead; full article unreviewed; preserve blocked/unavailable response')]:
 request=urllib.request.Request(url,headers={'User-Agent':'VoynichAI-local-research/1.0'});error=None
 try:
  with urllib.request.urlopen(request,timeout=30) as response:data=response.read(512001);status=response.status;headers=dict(response.headers);final=response.url
 except urllib.error.HTTPError as response:data=response.read(512001);status=response.code;headers=dict(response.headers);final=response.url;error=str(response)
 assert len(data)<=512000;p=O/(name+'.response');p.write_bytes(data);records.append(dict(name=name,url=url,final_url=final,status=status,path=p.as_posix(),bytes=len(data),sha256=sha(p),retrieved_utc=datetime.now(timezone.utc).isoformat(),headers=headers,access_error=error,scope=scope))
dump(Path('data/metadata/E179_prior_art_leads_v1.json'),records);print([{k:z[k] for k in ('name','status','bytes','scope')} for z in records])
