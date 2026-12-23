"""Bounded E038 primary-source acquisition, immutable payloads and append-only manifest."""
import argparse,json,hashlib,urllib.request,urllib.error,sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha
p=argparse.ArgumentParser();p.add_argument('candidate');p.add_argument('name');p.add_argument('url');p.add_argument('--kind',choices=['core','provenance','image'],default='core');a=p.parse_args()
base=ROOT/'data/raw/E038_sources';base.mkdir(parents=True,exist_ok=True);manifest=ROOT/'data/metadata/E038_acquisition.json';entries=load(manifest) if manifest.exists() else [];target=base/a.name;assert target.parent==base and not target.exists();assert sum(e['kind']!='image' for e in entries)<32 if a.kind!='image' else sum(e['kind']=='image' for e in entries)<8
if a.kind=='core':assert sum(e['candidate']==a.candidate and e['kind']=='core' for e in entries)<6
if a.kind=='image':assert sum(e['candidate']==a.candidate and e['kind']=='image' for e in entries)<2
assert sum(e.get('bytes',0) for e in entries)<100_000_000
row=dict(candidate=a.candidate,kind=a.kind,url=a.url,path=target.relative_to(ROOT).as_posix(),retrieved_utc=datetime.now(timezone.utc).isoformat());req=urllib.request.Request(a.url,headers={'User-Agent':'VoynichAI local research source audit','Accept':'*/*'})
try:
 with urllib.request.urlopen(req,timeout=35) as response:
  b=response.read(20_000_001);assert len(b)<=20_000_000,'asset cap';assert sum(e.get('bytes',0) for e in entries)+len(b)<=100_000_000,'total cap';target.write_bytes(b);row.update(status=response.status,final_url=response.url,bytes=len(b),sha256=sha(target),content_type=response.headers.get('Content-Type'))
except Exception as e:row.update(status='failed',error=str(e))
entries.append(row);dump(manifest,entries);print(json.dumps(row,ensure_ascii=True))
