from pathlib import Path,PurePosixPath
import sys,time,subprocess,urllib.request,urllib.error,hashlib,tarfile,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
from src.corpus.archive_schema_guard import member_allowed,schema_prefix
p=load('data/metadata/E526_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E526/v1');raw=Path('data/raw/E526_annotation_package');o.mkdir(parents=True,exist_ok=False);raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_archive_schema_guard'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 9 tests' in q.stderr;url=p['file']['links']['self'];part=raw/'project.tar.gz.partial';target=raw/'project.tar.gz';receipt=dict(url=url,status='incomplete')
class Redirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  if not resource_allowed(url,newurl):raise ValueError('Redirect outside exact resource')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
try:
 request=urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded annotation package schema review'})
 try:response=urllib.request.build_opener(Redirect()).open(request,timeout=30)
 except urllib.error.HTTPError as e:response=e
 with response,part.open('xb') as f:receipt['HTTP_status']=response.status;receipt['headers']=dict(response.headers);copy_body(response,f,3145728,start+120)
 assert receipt['HTTP_status']==200;part.rename(target);body=target.read_bytes();assert len(body)==p['file']['size'] and 'md5:'+hashlib.md5(body).hexdigest()==p['file']['checksum'];receipt.update(status='pass_source',raw_path=target.as_posix(),sha256=sha(target),bytes=len(body))
except Exception as e:receipt.update(error=dict(type=type(e).__name__,message=str(e)),partial_sha256=sha(part) if part.exists() else None)
dump(o/'source_receipt.json',receipt);assert receipt['status']=='pass_source';inventory=[];logical=0;ready=True
with tarfile.open(target,'r:gz') as archive:
 for member in archive:
  assert time.monotonic()-start<120
  kind='REGULAR' if member.isfile() else 'DIRECTORY' if member.isdir() else 'SYMLINK' if member.issym() else 'HARDLINK' if member.islnk() else 'UNSUPPORTED';allowed=member_allowed(member.name,kind,member.size);logical+=member.size if member.isfile() else 0;inventory.append(dict(name=member.name,type=kind,size=member.size,allowed=allowed));ready=ready and allowed
  if len(inventory)>2000 or logical>134217728:ready=False;break
 dump(o/'member_header_inventory.json',dict(complete=ready,members=inventory,declared_regular_bytes=logical,no_extraction=True))
 selected=sorted([r for r in inventory if r['type']=='REGULAR' and PurePosixPath(r['name']).name=='archetype.sql'],key=lambda r:r['name'])
 summary=dict(status='NOT_READY_ARCHIVE' if not ready else 'NOT_READY_NO_SCHEMA_MEMBER',members=len(inventory),logical_bytes=logical,selected_member=None,no_native_rows_or_pixels_decoded=True)
 if ready and selected:
  name=selected[0]['name'];f=archive.extractfile(name);assert f is not None
  with f:payload=f.read(524288)
  r=schema_prefix(payload,524288);prefix=r.pop('prefix');(o/'safe_schema_prefix.sql').write_bytes(prefix);tables=re.findall(rb'CREATE TABLE\s+([A-Za-z0-9_."]+)\s*\(',prefix,re.IGNORECASE);record=dict(**r,selected_member=name,prefix_bytes=len(prefix),prefix_sha256=sha(o/'safe_schema_prefix.sql'),table_names=[t.decode('ascii') for t in tables]);dump(o/'schema_prefix_metadata.json',record);summary.update(status='SCHEMA_PREFIX_ONLY_READY' if tables else 'NOT_READY_EARLY_BOUNDARY',selected_member=name,prefix_bytes=len(prefix),boundary=r['boundary'],boundary_keyword=r['boundary_keyword'],tables=len(tables))
summary['body_seconds']=time.monotonic()-start;dump(o/'summary.json',summary);print(summary,flush=True)
