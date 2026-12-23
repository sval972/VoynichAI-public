from pathlib import Path
from datetime import datetime,timezone
import sys,json,time,urllib.request,urllib.error,urllib.parse,hashlib,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
p=load('data/metadata/LR060_preregistration.json');verify_bindings(p['bindings']);o=Path('results/LR060');raw=Path('literature/raw/LR060');o.mkdir(parents=True,exist_ok=False);raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[]
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E464_capped_metadata'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0
class Redirect(urllib.request.HTTPRedirectHandler):
 def __init__(self,url):self.url=url;self.count=0
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  self.count+=1
  if self.count>2 or not resource_allowed(self.url,newurl):raise ValueError('Redirect outside exact resource')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(tag,url,cap):
 assert len(receipts)<2;part=raw/(tag+'.partial');target=raw/tag;handler=Redirect(url);r=dict(url=url,started_utc=datetime.now(timezone.utc).isoformat(),partial_path=part.as_posix(),status='incomplete')
 try:
  request=urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded public metadata review'})
  try:response=urllib.request.build_opener(handler).open(request,timeout=30)
  except urllib.error.HTTPError as e:response=e
  with response,part.open('xb') as f:r['HTTP_status']=response.status;r['headers']=dict(response.headers);copy_body(response,f,cap,start+120)
  assert r['HTTP_status']==200;part.rename(target);r.update(status='pass_source',raw_path=target.as_posix(),sha256=sha(target))
 except Exception as e:r.update(error=dict(type=type(e).__name__,message=str(e)),partial_sha256=sha(part) if part.exists() else None)
 r['redirects']=handler.count;receipts.append(r);dump(o/'receipts.json',receipts);return r
record_receipt=fetch('zenodo_record_18827108.json',p['api'],2097152);assert record_receipt['status']=='pass_source';record=load(record_receipt['raw_path']);assert record['id']==18827108;files=record['files'];readme=next(f for f in files if f['key']=='README.md');url=readme['links']['self'];parts=urllib.parse.urlsplit(url);assert parts.scheme=='https' and parts.netloc=='zenodo.org' and '18827108' in parts.path and ('README.md' in parts.path or '%2FREADME.md' in parts.path);assert readme['size']<=32768
receipt=fetch('README.md',url,32768);assert receipt['status']=='pass_source';body=Path(receipt['raw_path']).read_bytes();assert len(body)==readme['size'] and 'md5:'+hashlib.md5(body).hexdigest()==readme['checksum'];body.decode('utf8')
dump(o/'source_metadata.json',dict(record_id=record['id'],doi=record.get('doi'),created=record.get('created'),updated=record.get('updated'),metadata=record['metadata'],file_manifest=files,README_published_checksum_verified=True,no_archives_or_images_downloaded=True,not_Davis_original_database_certification=True));print(dict(files=[dict(name=f['key'],size=f['size'],checksum=f['checksum']) for f in files],body_seconds=time.monotonic()-start),flush=True)
