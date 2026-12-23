"""Bounded E024 primary source retrieval, one explicit URL per invocation."""
import sys,json,urllib.request,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_development_models import load,dump,sha
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None

def main():
 name,url=sys.argv[1:3];limit=int(sys.argv[3]) if len(sys.argv)>3 else 1000000;assert limit<=3000000 and Path(name).name==name
 mpath=R/'data/metadata/E024_source_manifest.json';m=load(mpath) if mpath.exists() else {'protocol_sha256':sha('experiments/E024_generator_audit_protocol_v1.md'),'files':[],'attempts':[],'transferred_bytes':0,'external_code_executed':False}
 assert len(m['attempts'])<20 and len(m['files'])<16;assert not any(x['name']==name for x in m['files']);out=R/'data/raw/E024_sources';out.mkdir(exist_ok=True);a={'name':name,'url':url,'time':datetime.now(timezone.utc).isoformat()}
 try:
  response=urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(url,headers={'User-Agent':'VoynichAI local source audit'}),timeout=30)
  with response:
   raw=response.read(min(limit,8000000-m['transferred_bytes'])+1);m['transferred_bytes']+=len(raw);a['bytes']=len(raw);assert len(raw)<=limit and m['transferred_bytes']<=8000000
   p=out/name;p.write_bytes(raw);m['files'].append({**a,'path':p.relative_to(R).as_posix(),'sha256':hashlib.sha256(raw).hexdigest(),'resolved_url':response.url,'status':response.status,'rights':'Pinned source audit; see source-specific license'});a['status']=response.status
 except Exception as e:a['error']=repr(e)
 m['attempts'].append(a);dump(mpath,m);print(a)
if __name__=='__main__':main()
