"""E018 bounded read-only public acquisition; exact bytes, redirects and failures."""
import argparse,hashlib,json,urllib.request,urllib.error
from datetime import datetime,timezone
from pathlib import Path
R=Path(__file__).resolve().parents[1];B=R/'data/raw/E018_sources';M=R/'data/metadata/E018_source_manifest.json';L=R/'logs/E018_acquisition.jsonl'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--url',required=True);ap.add_argument('--name',required=True);ap.add_argument('--role',choices=['document','corpus'],default='document');a=ap.parse_args()
 assert Path(a.name).name==a.name and a.url.startswith(('https://','http://'))
 B.mkdir(parents=True,exist_ok=True);m=json.loads(M.read_text(encoding='utf-8')) if M.exists() else {'experiment':'E018','protocol':'experiments/E018_provenance_protocol_v1.md','files':[]};dest=B/a.name
 if dest.exists():
  old=next(x for x in m['files'] if x['local_path']==dest.relative_to(R).as_posix());assert old['requested_url']==a.url and old['sha256']==hashlib.sha256(dest.read_bytes()).hexdigest();print('Verified existing '+a.name);return
 prior=[json.loads(x) for x in L.read_text(encoding='utf-8').splitlines()] if L.exists() else [];used_attempts=sum(1+len(x.get('redirects',[])) for x in prior)
 assert used_attempts<40 and sum(x['role']==a.role for x in m['files'])<(20 if a.role=='document' else 2)
 remaining=min(20_000_000,60_000_000-sum(x['bytes'] for x in m['files']));assert remaining>0
 row={'requested_url':a.url,'name':a.name,'role':a.role,'time':datetime.now(timezone.utc).isoformat(),'redirects':[]}
 class Redirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,req,fp,code,msg,headers,newurl):
   assert used_attempts+1+len(row['redirects'])<40
   row['redirects'].append({'from':req.full_url,'to':newurl,'status':code})
   return super().redirect_request(req,fp,code,msg,headers,newurl)
 try:
  req=urllib.request.Request(a.url,headers={'User-Agent':'VoynichAI research provenance audit'})
  with urllib.request.build_opener(Redirect()).open(req,timeout=20) as f:
   row.update({'resolved_url':f.url,'status':f.status,'content_type':f.headers.get('Content-Type')});assert int(f.headers.get('Content-Length','0'))<=remaining,'Declared size exceeds cap';data=f.read(remaining+1);assert len(data)<=remaining,'Size exceeds cap'
  row.update({'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'local_path':dest.relative_to(R).as_posix()});dest.write_bytes(data);m['files'].append(row.copy());M.write_text(json.dumps(m,indent=2)+'\n',encoding='utf-8');row['outcome']='saved'
 except Exception as e:
  row.update({'outcome':'failed','error':str(e)})
  if isinstance(e,urllib.error.HTTPError):row['status']=e.code;row['resolved_url']=e.url
 with L.open('a',encoding='utf-8') as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row))
if __name__=='__main__':main()
