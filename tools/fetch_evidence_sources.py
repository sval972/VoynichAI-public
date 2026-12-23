import sys,json,hashlib,urllib.request,urllib.error
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_development_models import sha,dump
out=R/'data/raw/E021_sources';out.mkdir(exist_ok=False)
manifest={'protocol_sha256':sha('experiments/E021_synthesis_protocol_v1.md'),'revision':'66f8adaadc120f93e8a4c906685ba66a9d3ab847','files':[],'attempts':[],'external_code_executed':False}
base='https://raw.githubusercontent.com/lrozanova/voynich-units/'+manifest['revision']+'/'
assets=[('README.md',base+'README.md'),('reproduce_edge_order.py',base+'analysis/reproduce_edge_order.py'),('commit.json','https://api.github.com/repos/lrozanova/voynich-units/commits/'+manifest['revision'])]
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
opener=urllib.request.build_opener(NoRedirect())
for name,url in assets:
 a={'name':name,'url':url,'time':datetime.now(timezone.utc).isoformat()}
 try:
  with opener.open(urllib.request.Request(url,headers={'User-Agent':'VoynichAI local scholarly source audit','Accept':'application/vnd.github+json' if name=='commit.json' else '*/*'}),timeout=30) as response:
   raw=response.read(1000001);assert len(raw)<=1000000;assert sum(f['bytes'] for f in manifest['files'])+len(raw)<=4000000
   p=out/name;p.write_bytes(raw);f={**a,'path':p.relative_to(R).as_posix(),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'resolved_url':response.url,'status':response.status,'rights':'Local source inspection only; redistribution not assumed'};manifest['files'].append(f);a.update(status=response.status,bytes=len(raw))
 except Exception as e:a.update(error=repr(e))
 manifest['attempts'].append(a);dump(R/'data/metadata/E021_source_manifest.json',manifest);print(a)
