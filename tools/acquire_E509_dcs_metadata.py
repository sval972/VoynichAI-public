from pathlib import Path
from datetime import datetime,timezone
import sys,time,json,re,base64,hashlib,subprocess,urllib.request,urllib.error,urllib.parse
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
p=load('data/metadata/E509_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E509/v1');raw=Path('data/raw/E509_DCS_metadata');o.mkdir(parents=True,exist_ok=False);raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[]
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E464_capped_metadata'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0
class Redirect(urllib.request.HTTPRedirectHandler):
 def __init__(self,url):self.url=url;self.count=0
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  self.count+=1
  if self.count>2 or not resource_allowed(self.url,newurl):raise ValueError('Redirect outside exact resource')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(tag,url,cap):
 assert len(receipts)<4 and time.monotonic()-start<120
 part=raw/(tag+'.json.partial');target=raw/(tag+'.json');handler=Redirect(url);r=dict(tag=tag,url=url,status='incomplete',started_utc=datetime.now(timezone.utc).isoformat(),partial_path=part.as_posix());value=None
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded public corpus metadata research','Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2026-03-10'})
  try:response=urllib.request.build_opener(handler).open(req,timeout=30)
  except urllib.error.HTTPError as e:response=e
  with response,part.open('xb') as f:r['HTTP_status']=response.status;r['headers']=dict(response.headers);copy_body(response,f,cap,start+120)
  assert r['HTTP_status']==200;value=json.loads(part.read_bytes());part.rename(target);r.update(status='pass_source',raw_path=target.as_posix(),sha256=sha(target))
 except Exception as e:r.update(error=dict(type=type(e).__name__,message=str(e)),partial_sha256=sha(part) if part.exists() else None)
 r.update(redirects=handler.count,received_bytes=(target.stat().st_size if target.exists() else part.stat().st_size if part.exists() else 0));receipts.append(r);dump(o/'receipts.json',receipts);print(dict(tag=tag,status=r['status'],bytes=r['received_bytes']),flush=True);return value
base='https://api.github.com/repos/'+p['repository'];ref=fetch('ref',base+'/git/ref/heads/'+p['branch'],p['ref_cap']);selection=dict(status='NOT_READY',commit=None,readme=None,files=None,corpus_body_reads=0)
try:
 assert ref is not None and ref['ref']=='refs/heads/'+p['branch'] and ref['object']['type']=='commit';commit=ref['object']['sha'];assert re.fullmatch('[0-9a-f]{40}',commit);selection['commit']=commit
 def directory(path,tag):
  entries=fetch(tag,base+'/contents/'+path+'?ref='+commit,p['listing_cap']);assert type(entries) is list and len(entries)<1000
  assert all(type(z) is dict and z['path'].startswith(path+'/') and z['type'] in ['file','dir'] and '/' not in z['path'][len(path)+1:] for z in entries);return entries
 entries=directory(p['base_path'],'conllu_directory');selection['directory_entries']=entries;readmes=[z for z in entries if z['type']=='file' and z['name'].lower()=='readme.md'];filedirs=[z for z in entries if z['type']=='dir' and z['name']=='files'];assert len(readmes)<=1 and len(filedirs)<=1
 if readmes:
  entry=readmes[0];document=fetch('readme',base+'/contents/'+entry['path']+'?ref='+commit,p['readme_cap']);assert document['type']=='file' and document['path']==entry['path'] and document['sha']==entry['sha'] and document['encoding']=='base64';body=base64.b64decode(document['content']);assert len(body)==document['size'];blob=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();assert blob==document['sha'];target=raw/'conllu_readme.md';target.write_bytes(body);selection['readme']=dict(path=entry['path'],raw_path=target.as_posix(),sha256=sha(target),git_blob_sha=blob,bytes=len(body))
 if filedirs:
  files=directory(filedirs[0]['path'],'files_directory');selection['files']=[{k:z[k] for k in ['name','path','type','sha','size']} for z in files];selection['file_count_metadata_only']=len(files)
 selection['status']='PINNED_METADATA_READY' if selection['readme'] is not None and selection['files'] is not None else 'PINNED_PARTIAL_METADATA'
except Exception as e:selection['error']=dict(type=type(e).__name__,message=str(e))
dump(o/'selection.json',selection);dump(o/'summary.json',dict(status='pass_execution',selection_status=selection['status'],commit=selection['commit'],requests=len(receipts),received_bytes=sum(r['received_bytes'] for r in receipts),body_seconds=time.monotonic()-start,corpus_body_reads=0,model_downloads=0));print(dict(selection_status=selection['status'],commit=selection['commit']),flush=True)
