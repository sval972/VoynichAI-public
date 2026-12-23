from pathlib import Path,PurePosixPath
from datetime import datetime,timezone
import sys,json,time,urllib.request,urllib.error,urllib.parse,hashlib,base64,tarfile,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
p=load('data/metadata/E529_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E529/v1');raw=Path('data/raw/E529_Archetype_source');o.mkdir(parents=True,exist_ok=False);raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[];base='https://api.github.com/repos/'+p['repository']
class Redirect(urllib.request.HTTPRedirectHandler):
 def __init__(self,url):self.url=url
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  if not resource_allowed(self.url,newurl):raise ValueError('Redirect outside exact resource')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(tag,url,cap):
 assert len(receipts)<8 and time.monotonic()-start<120;part=raw/(tag+'.partial');target=raw/tag;r=dict(url=url,started_utc=datetime.now(timezone.utc).isoformat(),status='incomplete',partial_path=part.as_posix())
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI pinned public coordinate source inspection','Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2026-03-10'})
  try:response=urllib.request.build_opener(Redirect(url)).open(req,timeout=30)
  except urllib.error.HTTPError as e:response=e
  with response,part.open('xb') as f:r['HTTP_status']=response.status;r['headers']=dict(response.headers);copy_body(response,f,cap,start+120)
  assert r['HTTP_status']==200;part.rename(target);r.update(status='pass_source',raw_path=target.as_posix(),sha256=sha(target))
 except Exception as e:r.update(error=dict(type=type(e).__name__,message=str(e)),partial_sha256=sha(part) if part.exists() else None)
 receipts.append(r);dump(o/'receipts.json',receipts);return r
tags_receipt=fetch('tags.json',base+'/git/matching-refs/tags/',2097152);assert tags_receipt['status']=='pass_source';tags=load(tags_receipt['raw_path']);assert type(tags) is list;chosen=None
for name in ['refs/tags/2.7','refs/tags/v2.7']:
 matches=[t for t in tags if t['ref']==name]
 if matches:assert len(matches)==1;chosen=matches[0];break
mode='DOCUMENTED_2_7_TAG' if chosen else 'CURRENT_MASTER_CONDITIONAL_LEAD'
if chosen is None:
 r=fetch('master_ref.json',base+'/git/ref/heads/master',262144);assert r['status']=='pass_source';chosen=load(r['raw_path'])
obj=chosen['object']
if obj['type']=='tag':
 r=fetch('annotated_tag.json',base+'/git/tags/'+obj['sha'],262144);assert r['status']=='pass_source';obj=load(r['raw_path'])['object']
assert obj['type']=='commit' and re.fullmatch('[0-9a-f]{40}',obj['sha']);commit=obj['sha'];r=fetch('commit.json',base+'/git/commits/'+commit,262144);assert r['status']=='pass_source';commit_record=load(r['raw_path']);assert commit_record['sha']==commit;tree_sha=commit_record['tree']['sha'];r=fetch('tree.json',base+'/git/trees/'+tree_sha+'?recursive=1',4194304);assert r['status']=='pass_source';tree=load(r['raw_path']);assert tree['sha']==tree_sha and not tree['truncated'];blobs=[f for f in tree['tree'] if f['type']=='blob'];selected=[f for f in blobs if f['path']=='digipal/models.py' and f.get('size',0)<=1048576];js=sorted([f for f in blobs if f['path'].endswith('.js') and 'annotat' in PurePosixPath(f['path']).name and not any(v in PurePosixPath(f['path']).parts for v in ['vendor','node_modules']) and f.get('size',0)<=1048576],key=lambda f:f['path']);selected+=js[:3];dump(o/'frozen_selected_source_paths.json',dict(mode=mode,selected_ref=chosen['ref'],commit=commit,tree_sha=tree_sha,files=selected,exact_runtime_identity='UNESTABLISHED',before_source_body_inspection=True));files=[]
for i,entry in enumerate(selected):
 r=fetch(f'file_{i}_contents.json',base+'/contents/'+urllib.parse.quote(entry['path'],safe='/')+'?ref='+commit,2097152)
 if r['status']!='pass_source':files.append(dict(selection=entry,status='NOT_READY'));continue
 metadata=load(r['raw_path']);assert metadata['encoding']=='base64' and metadata['sha']==entry['sha'] and metadata['path']==entry['path'];body=base64.b64decode(metadata['content']);assert len(body)==metadata['size']==entry['size'] and hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==entry['sha'];path=raw/f'file_{i}.source.txt';path.write_bytes(body);body.decode('utf8');files.append(dict(selection=entry,status='READY_SOURCE_ONLY',raw_path=path.as_posix(),sha256=sha(path),bytes=len(body)))
with tarfile.open('data/raw/E526_annotation_package/project.tar.gz','r:gz') as archive:
 f=archive.extractfile('digipal_project/settings.py');assert f is not None
 with f:settings=f.read(2049)
assert len(settings)==77;path=raw/'archived_project_settings.source.txt';path.write_bytes(settings);settings.decode('utf8');dump(o/'source_file_inventory.json',dict(mode=mode,commit=commit,files=files,settings=dict(raw_path=path.as_posix(),bytes=77,sha256=sha(path)),no_source_execution=True));dump(o/'summary.json',dict(status='pass_acquisition_source_only',mode=mode,commit=commit,source_files_ready=sum(f['status']=='READY_SOURCE_ONLY' for f in files),requests=len(receipts),body_seconds=time.monotonic()-start,exact_runtime_identity='UNESTABLISHED',no_native_or_pixel_values=True));print(load(o/'summary.json'),flush=True)
