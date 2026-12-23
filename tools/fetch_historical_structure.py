"""Bounded public-source acquisition for E012, preserving every attempt."""
import argparse,hashlib,json,sys,urllib.request,urllib.error
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'data/raw/E012_sources';MAN=ROOT/'data/metadata/E012_source_manifest.json';LOG=ROOT/'logs/E012_acquisition.jsonl'
MAX=20_000_000;TOTAL=60_000_000

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--url',required=True);ap.add_argument('--name',required=True);ap.add_argument('--role',choices=['document','corpus'],required=True);args=ap.parse_args()
 if Path(args.name).name!=args.name or not args.url.startswith('https://'):raise ValueError('Use a local filename and public HTTPS URL')
 BASE.mkdir(parents=True,exist_ok=True);m=json.loads(MAN.read_text()) if MAN.exists() else {'experiment':'E012','protocol':'experiments/E012_source_protocol_v1.md','files':[]}
 dest=BASE/args.name
 if dest.exists():
  old=next(x for x in m['files'] if x['local_path']==dest.relative_to(ROOT).as_posix());assert old['sha256']==hashlib.sha256(dest.read_bytes()).hexdigest() and old['requested_url']==args.url
  print('Verified existing '+args.name);return
 if sum(x['role']==args.role for x in m['files'])>=(8 if args.role=='document' else 2):raise ValueError('Prospective file-count cap reached')
 used=sum(x['bytes'] for x in m['files'])
 for attempt in range(3):
  row={'time':datetime.now(timezone.utc).isoformat(),'url':args.url,'name':args.name,'role':args.role,'attempt':attempt+1}
  try:
   req=urllib.request.Request(args.url,headers={'User-Agent':'VoynichAI research/source-audit'})
   with urllib.request.urlopen(req,timeout=25) as response:
    if int(response.headers.get('Content-Length','0'))>min(MAX,TOTAL-used):raise ValueError('Declared source exceeds acquisition cap')
    body=response.read(min(MAX,TOTAL-used)+1)
    if len(body)>min(MAX,TOTAL-used):raise ValueError('Source exceeds acquisition cap')
    row.update({'resolved_url':response.url,'content_type':response.headers.get('Content-Type'),'status':response.status,'bytes':len(body)})
   dest.write_bytes(body);item={**row,'requested_url':args.url,'local_path':dest.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(body).hexdigest()};m['files'].append(item)
   MAN.write_text(json.dumps(m,indent=2)+'\n',encoding='utf-8')
   with LOG.open('a',encoding='utf-8') as f:f.write(json.dumps({**row,'outcome':'saved'})+'\n')
   print(json.dumps(item));return
  except Exception as e:
   with LOG.open('a',encoding='utf-8') as f:f.write(json.dumps({**row,'outcome':'failed','error':str(e)})+'\n')
   print('Attempt '+str(attempt+1)+': '+str(e),flush=True)
   if isinstance(e,ValueError) or (isinstance(e,urllib.error.HTTPError) and e.code in [401,403,404]):raise
 raise RuntimeError('E012 bounded acquisition failed')
if __name__=='__main__':main()
