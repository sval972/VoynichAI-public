from pathlib import Path
from datetime import datetime,timezone
import sys,time,subprocess,urllib.request,urllib.error,hashlib
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
from tools.E486_derivative_request import request_for
p=load('data/metadata/E486_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E486/v1');o.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E486_Indic_derivatives');raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[];cases=[]
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E486_derivative_request','tests.test_E464_capped_metadata'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 8 tests' in q.stderr
class Redirect(urllib.request.HTTPRedirectHandler):
 def __init__(self,url):self.url=url;self.count=0
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  self.count+=1
  if self.count>2 or not resource_allowed(self.url,newurl):raise ValueError('Redirect outside exact resource')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
for c in p['selected']:
 i=c['case'];request=request_for(load(c['info_path']),c['selection']);assert request==c['request'];target=raw/('case'+str(i)+'.jpg');part=target.with_name(target.name+'.partial');handler=Redirect(request['url']);r=dict(case=i,url=request['url'],status='incomplete',partial_path=part.as_posix(),started_utc=datetime.now(timezone.utc).isoformat());receipts.append(r);result=dict(case=i,status='NOT_READY',request=request)
 try:
  assert time.monotonic()-start<120
  req=urllib.request.Request(r['url'],headers={'User-Agent':'VoynichAI fixed historical derivative source research'})
  try:response=urllib.request.build_opener(handler).open(req,timeout=30)
  except urllib.error.HTTPError as e:response=e
  with response,part.open('xb') as f:r['HTTP_status']=response.status;r['headers']=dict(response.headers);copy_body(response,f,p['maximum_bytes'],start+120)
  r['received_bytes']=part.stat().st_size;assert r['HTTP_status']==200
  part.rename(target);r.update(status='pass_source',raw_path=target.as_posix(),sha256=sha(target))
  assert r['headers'].get('Content-Type',r['headers'].get('content-type','')).split(';')[0].lower()=='image/jpeg'
  with Image.open(target) as im:
   assert im.format=='JPEG' and im.width==4000 and im.height in request['allowed_heights'] and im.width*im.height<=16000000
   rgb=im.convert('RGB');decoded=hashlib.sha256(rgb.tobytes()).hexdigest();dims=list(rgb.size);rgb.close()
  result.update(status='READY',raw_image=target.as_posix(),raw_sha256=r['sha256'],RGB_decoded_sha256=decoded,dimensions=dims,mode='RGB')
 except Exception as e:r.update(error=dict(type=type(e).__name__,message=str(e)),received_bytes=target.stat().st_size if target.exists() else part.stat().st_size if part.exists() else 0,partial_sha256=sha(part) if part.exists() else None)
 r['redirects']=handler.count;cases.append(result);dump(o/'receipts.json',receipts);dump(o/'cases.json',cases);print(dict(case=i,status=result['status']),flush=True)
dump(o/'summary.json',dict(status='pass_execution',ready_images=sum(c['status']=='READY' for c in cases),requests=len(receipts),received_bytes=sum(r['received_bytes'] for r in receipts),body_seconds=time.monotonic()-start,manual_views=0,server_resampled_derivatives=True))
