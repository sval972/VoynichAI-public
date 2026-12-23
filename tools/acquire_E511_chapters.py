from pathlib import Path
from datetime import datetime,timezone
import sys,time,subprocess,json,hashlib,urllib.request,urllib.error,urllib.parse,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
p=load('data/metadata/E511_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E511/v1');raw=Path('data/raw/E511_DCS_TRAIN_chapters');o.mkdir(parents=True,exist_ok=False);raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[];cases=[];bodybytes=0
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E464_capped_metadata'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0
class Redirect(urllib.request.HTTPRedirectHandler):
 def __init__(self,url):self.url=url;self.count=0
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  self.count+=1
  if self.count>2 or not resource_allowed(self.url,newurl):raise ValueError('Redirect outside exact resource')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(tag,url,cap,suffix):
 assert len(receipts)<16 and time.monotonic()-start<600;part=raw/(tag+suffix+'.partial');target=raw/(tag+suffix);handler=Redirect(url);r=dict(tag=tag,url=url,status='incomplete',started_utc=datetime.now(timezone.utc).isoformat(),partial_path=part.as_posix())
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI fixed public TRAIN corpus source research','Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2026-03-10'})
  try:response=urllib.request.build_opener(handler).open(req,timeout=30)
  except urllib.error.HTTPError as e:response=e
  with response,part.open('xb') as f:r['HTTP_status']=response.status;r['headers']=dict(response.headers);copy_body(response,f,cap,start+600)
  assert r['HTTP_status']==200;part.rename(target);r.update(status='pass_source',raw_path=target.as_posix(),sha256=sha(target))
 except Exception as e:r.update(error=dict(type=type(e).__name__,message=str(e)),partial_sha256=sha(part) if part.exists() else None)
 r.update(redirects=handler.count,received_bytes=target.stat().st_size if target.exists() else part.stat().st_size if part.exists() else 0);receipts.append(r);dump(o/'receipts.json',receipts);return r
for i,folder in enumerate(p['folders']):
 c=dict(case=i,folder=folder,status='NOT_READY',selected=None,body=None);assert folder['role']=='PRIOR_TRAIN' and folder['values_exposed']==False
 try:
  path=urllib.parse.quote(folder['path'],safe='/');commit=folder['commit'];lr=fetch(f'case_{i}_listing','https://api.github.com/repos/OliverHellwig/sanskrit/contents/'+path+'?ref='+commit,p['listing_cap'],'.json');assert lr['status']=='pass_source';entries=json.loads(Path(lr['raw_path']).read_bytes());assert type(entries) is list and len(entries)<1000
  assert all(z['path'].startswith(folder['path']+'/') and '/' not in z['path'][len(folder['path'])+1:] for z in entries);eligible=sorted([z for z in entries if z['type']=='file' and z['name'].endswith('.conllu')],key=lambda z:z['name']);assert eligible;selected=eligible[0];c['selected']={k:selected[k] for k in ['name','path','type','sha','size']};assert 0<selected['size']<=p['body_cap'] and bodybytes+selected['size']<=p['total_body_cap'] and re.fullmatch('[0-9a-f]{40}',selected['sha'])
  url='https://raw.githubusercontent.com/OliverHellwig/sanskrit/'+commit+'/'+urllib.parse.quote(selected['path'],safe='/');br=fetch(f'case_{i}_chapter',url,p['body_cap'],'.conllu');assert br['status']=='pass_source';body=Path(br['raw_path']).read_bytes();bodybytes+=len(body);assert len(body)==selected['size'] and hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==selected['sha'];c.update(status='READY_TRAIN_SOURCE',body=dict(raw_path=br['raw_path'],sha256=br['sha256'],git_blob_sha=selected['sha'],bytes=len(body),text_values_not_inspected_or_featured=True))
 except Exception as e:c['error']=dict(type=type(e).__name__,message=str(e))
 cases.append(c);dump(o/'cases.json',cases);print(dict(case=i,status=c['status'],selected_path=c['selected']['path'] if c['selected'] else None,bodybytes=c['body']['bytes'] if c['body'] else 0),flush=True)
dump(o/'exposure_log.json',dict(source_stage='E511',TRAIN_raw_body_files_received=sum(c['body'] is not None for c in cases),TRAIN_body_feature_extractions=0,PRIOR_VAL_body_values=0,PRIOR_FINAL_body_values=0,native_values=0,script_or_representation_not_adopted=True));dump(o/'summary.json',dict(status='pass_execution',cases=8,ready=sum(c['status']=='READY_TRAIN_SOURCE' for c in cases),refused=sum(c['status']!='READY_TRAIN_SOURCE' for c in cases),requests=len(receipts),body_bytes=bodybytes,body_seconds=time.monotonic()-start,corpus_parser_or_prior_not_qualified=True))
