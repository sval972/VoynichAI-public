from pathlib import Path
from datetime import datetime,timezone
import sys,time,subprocess,urllib.request,urllib.error,hashlib
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
p=load('data/metadata/E488_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E488/v1');o.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E488_Jaina_next_face');raw.mkdir(parents=True,exist_ok=False);target=raw/'1v.jpg';part=raw/'1v.jpg.partial';start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E484_manifest_leaf','tests.test_E464_capped_metadata'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 10 tests' in q.stderr
class Redirect(urllib.request.HTTPRedirectHandler):
 count=0
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  self.count+=1
  if self.count>2 or not resource_allowed(p['url'],newurl):raise ValueError('Redirect outside exact resource')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
handler=Redirect();r=dict(url=p['url'],status='incomplete',partial_path=part.as_posix(),started_utc=datetime.now(timezone.utc).isoformat());result=dict(status='NOT_READY')
try:
 req=urllib.request.Request(p['url'],headers={'User-Agent':'VoynichAI fixed next manuscript face source research'})
 try:response=urllib.request.build_opener(handler).open(req,timeout=30)
 except urllib.error.HTTPError as e:response=e
 with response,part.open('xb') as f:r['HTTP_status']=response.status;r['headers']=dict(response.headers);copy_body(response,f,p['maximum_bytes'],start+60)
 r['received_bytes']=part.stat().st_size;assert r['HTTP_status']==200;part.rename(target);r.update(status='pass_source',raw_path=target.as_posix(),sha256=sha(target))
 assert r['headers'].get('Content-Type',r['headers'].get('content-type','')).split(';')[0].lower()=='image/jpeg'
 sw,sh=p['selection']['image_dimensions']
 with Image.open(target) as im:
  w,h=im.size;assert im.format=='JPEG' and w in [3999,4000] and abs(h*sw-w*sh)<=2*sw and w*h<=16000000
  rgb=im.convert('RGB');decoded=hashlib.sha256(rgb.tobytes()).hexdigest();nh=(1800*h+w//2)//w;view=rgb.resize((1800,nh),Image.Resampling.LANCZOS);viewpath=o/'1v_whole.png';view.save(viewpath)
  result.update(status='READY',raw_image=target.as_posix(),dimensions=[w,h],RGB_decoded_sha256=decoded,view=viewpath.as_posix(),view_dimensions=[1800,nh],view_sha256=sha(viewpath),view_RGB_sha256=hashlib.sha256(view.tobytes()).hexdigest());view.close();rgb.close()
except Exception as e:r.update(error=dict(type=type(e).__name__,message=str(e)),received_bytes=target.stat().st_size if target.exists() else part.stat().st_size if part.exists() else 0,partial_sha256=sha(part) if part.exists() else None)
r['redirects']=handler.count;dump(o/'receipt.json',r);dump(o/'source_readiness.json',result);dump(o/'summary.json',dict(status='pass_execution',source_ready=result['status']=='READY',received_bytes=r['received_bytes'],body_seconds=time.monotonic()-start,manual_views=0));print(result)
