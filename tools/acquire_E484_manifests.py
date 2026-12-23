from pathlib import Path
from datetime import datetime,timezone
import sys,time,subprocess,urllib.request,urllib.error,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
from tools.E484_manifest_leaf import select_leaf
p=load('data/metadata/E484_preregistration.json');verify_bindings(p['bindings'])
o=Path('results/E484/v1');o.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E484_Indic_manifests');raw.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E484_manifest_leaf','tests.test_E464_capped_metadata'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 10 tests' in q.stderr
class Redirect(urllib.request.HTTPRedirectHandler):
 def __init__(self,url):self.url=url;self.count=0
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  self.count+=1
  if self.count>2 or not resource_allowed(self.url,newurl):raise ValueError('Redirect outside exact resource')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
receipts=[];cases=[]
for i,r0 in enumerate(p['selected']):
 part=raw/('case'+str(i)+'.json.partial');target=raw/('case'+str(i)+'.json');handler=Redirect(r0['manifest_url']);selection=None
 r=dict(case=i,url=r0['manifest_url'],label=r0['selected_first_text_leaf_label'],status='incomplete',started_utc=datetime.now(timezone.utc).isoformat(),partial_path=part.as_posix())
 try:
  assert time.monotonic()-start<120
  req=urllib.request.Request(r['url'],headers={'User-Agent':'VoynichAI fixed public historical manuscript metadata research'})
  try:response=urllib.request.build_opener(handler).open(req,timeout=30)
  except urllib.error.HTTPError as e:response=e
  with response,part.open('xb') as f:
   r['HTTP_status']=response.status;r['headers']=dict(response.headers);copy_body(response,f,p['maximum_each_bytes'],start+120)
  r['received_bytes']=part.stat().st_size;assert r['HTTP_status']==200
  m=json.loads(part.read_bytes());part.rename(target);r.update(status='pass_source',raw_path=target.as_posix(),sha256=sha(target))
  try:selection=select_leaf(m,r['label']);r['selection_status']='READY'
  except ValueError as e:r.update(selection_status='NOT_READY',selection_error=str(e))
 except Exception as e:r.update(error=dict(type=type(e).__name__,message=str(e)),received_bytes=part.stat().st_size if part.exists() else 0,partial_sha256=sha(part) if part.exists() else None)
 r['redirects']=handler.count;receipts.append(r);cases.append(dict(case=i,selection=selection));dump(o/'receipts.json',receipts);dump(o/'selections.json',cases);print(dict(case=i,status=r['status'],selection=selection),flush=True)
dump(o/'summary.json',dict(status='pass_execution',available_sources=sum(r['status']=='pass_source' for r in receipts),ready_cases=sum(r['selection'] is not None for r in cases),received_bytes=sum(r['received_bytes'] for r in receipts),body_seconds=time.monotonic()-start,manual_views=0,images_downloaded=0))
