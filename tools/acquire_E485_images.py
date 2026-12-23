from pathlib import Path
from datetime import datetime,timezone
import sys,time,subprocess,urllib.request,urllib.error,json,hashlib
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
from tools.E485_image_info import validate_info
p=load('data/metadata/E485_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E485/v1');o.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E485_Indic_leaves');raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[];cases=[]
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E485_image_info','tests.test_E464_capped_metadata'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 10 tests' in q.stderr
class Redirect(urllib.request.HTTPRedirectHandler):
 def __init__(self,url):self.url=url;self.count=0
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  self.count+=1
  if self.count>2 or not resource_allowed(self.url,newurl):raise ValueError('Redirect outside exact resource')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(url,target,cap,case,kind):
 part=target.with_name(target.name+'.partial');handler=Redirect(url);r=dict(case=case,kind=kind,url=url,status='incomplete',partial_path=part.as_posix(),started_utc=datetime.now(timezone.utc).isoformat());receipts.append(r)
 try:
  assert time.monotonic()-start<180
  req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI fixed historical script image source research'})
  try:response=urllib.request.build_opener(handler).open(req,timeout=30)
  except urllib.error.HTTPError as e:response=e
  with response,part.open('xb') as f:r['HTTP_status']=response.status;r['headers']=dict(response.headers);copy_body(response,f,cap,start+180)
  r['received_bytes']=part.stat().st_size;assert r['HTTP_status']==200
  part.rename(target);r.update(status='pass_source',raw_path=target.as_posix(),sha256=sha(target))
 except Exception as e:r.update(error=dict(type=type(e).__name__,message=str(e)),received_bytes=part.stat().st_size if part.exists() else 0,partial_sha256=sha(part) if part.exists() else None)
 r['redirects']=handler.count;dump(o/'receipts.json',receipts);return r
for record in p['selected']:
 i=record['case'];s=record['selection'];case=dict(case=i,status='NOT_READY',selection=s);cases.append(case)
 r=fetch(s['service']['@id']+'/info.json',raw/('case'+str(i)+'_info.json'),p['metadata_bytes'],i,'metadata')
 if r['status']=='pass_source':
  try:
   request=validate_info(load(r['raw_path']),s);case['validated_request']=request
   r=fetch(request['image_url'],raw/('case'+str(i)+'.jpg'),p['image_bytes'],i,'image')
   if r['status']=='pass_source':
    mime=r['headers'].get('Content-Type',r['headers'].get('content-type','')).split(';')[0].lower();assert mime=='image/jpeg'
    with Image.open(r['raw_path']) as im:
     assert im.format=='JPEG' and list(im.size)==request['dimensions'];rgb=im.convert('RGB');decoded=hashlib.sha256(rgb.tobytes()).hexdigest();rgb.close()
    case.update(status='READY',raw_image=r['raw_path'],raw_sha256=r['sha256'],RGB_decoded_sha256=decoded,mode='RGB',dimensions=request['dimensions'])
  except Exception as e:case['error']=dict(type=type(e).__name__,message=str(e))
 dump(o/'cases.json',cases);print(dict(case=i,status=case['status']),flush=True)
dump(o/'summary.json',dict(status='pass_execution',ready_images=sum(c['status']=='READY' for c in cases),requests=len(receipts),received_bytes=sum(r['received_bytes'] for r in receipts),body_seconds=time.monotonic()-start,manual_views=0))
