from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error,urllib.parse,subprocess,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import copy_body,resource_allowed
p=load('data/metadata/E517_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E517_resolution_binding_v1.json')['bindings']);assert load('results/E517/v1/resolution_status.json')['status']=='RESOLVED_BINARY_RUNTIME';o=Path('results/E517/v1');wheels=Path('data/raw/E517_runtime/wheels');wheels.mkdir(parents=True,exist_ok=False);env=Path(p['env_path']);assert not env.exists() and env.resolve().is_relative_to(Path.cwd());start=time.monotonic();receipts=[];total=0
class Redirect(urllib.request.HTTPRedirectHandler):
 def __init__(self,url):self.url=url;self.count=0
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  self.count+=1
  if self.count>2 or not resource_allowed(self.url,newurl):raise ValueError('Redirect outside exact resource')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
for i,item in enumerate(load(o/'locked_wheels.json')):
 assert time.monotonic()-start<600;handler=Redirect(item['url']);part=wheels/(item['filename']+'.partial');target=wheels/item['filename'];r=dict(index=i,name=item['name'],version=item['version'],url=item['url'],status='incomplete')
 try:
  req=urllib.request.Request(item['url'],headers={'User-Agent':'VoynichAI frozen public software wheel acquisition'})
  with urllib.request.build_opener(handler).open(req,timeout=30) as response,part.open('xb') as f:assert response.status==200;r['headers']=dict(response.headers);copy_body(response,f,min(p['per_wheel_cap'],p['total_wheel_cap']-total),start+600)
  total+=part.stat().st_size;assert total<=p['total_wheel_cap'] and sha(part)==item['sha256'];part.rename(target);r.update(status='pass_source',raw_path=target.as_posix(),sha256=sha(target),bytes=target.stat().st_size,redirects=handler.count)
 except Exception as e:r.update(error=dict(type=type(e).__name__,message=str(e)),partial_path=part.as_posix(),partial_sha256=sha(part) if part.exists() else None);receipts.append(r);dump(o/'wheel_receipts.json',receipts);raise
 receipts.append(r);dump(o/'wheel_receipts.json',receipts);print(dict(wheel=i,name=item['name'],bytes=r['bytes']),flush=True)
args=[sys.executable,'-m','pip','--isolated','--disable-pip-version-check','--cache-dir',str(Path('cache/pip_E517').resolve()),'install','--no-index','--find-links',str(wheels.resolve()),'--target',str(env.resolve()),'--no-deps','--require-hashes','--no-compile','--no-warn-script-location','-r',str((o/'locked_requirements.txt').resolve())];q=subprocess.run(args,capture_output=True,text=True,timeout=300);(o/'installer.stdout.txt').write_text(q.stdout,encoding='utf8');(o/'installer.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0;dump(o/'install_status.json',dict(status='INSTALLED_PROJECT_LOCAL_OFFLINE',wheel_bytes=total,distributions=len(receipts),env_path=env.as_posix(),body_seconds=time.monotonic()-start,no_global_environment_change=True,no_corpus_or_model_inputs=True));print(load(o/'install_status.json'),flush=True)
