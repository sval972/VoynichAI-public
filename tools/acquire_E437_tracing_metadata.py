from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error,urllib.parse,subprocess,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E433_git_blob import validate
p=load('data/metadata/E437_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E437/v1');o.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E437_tracing_metadata');raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[];status='incomplete';total=0
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E433_git_blob'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 6 tests' in q.stderr
class Redirect(urllib.request.HTTPRedirectHandler):
    def __init__(self):self.count=0
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.count+=1;u=urllib.parse.urlsplit(newurl)
        if self.count>2 or u.scheme!='https' or u.hostname!='raw.githubusercontent.com':raise ValueError('Unapproved source redirect')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
try:
    for item in p['selected_files']:
        assert time.monotonic()-start<p['maximum_seconds'];target=(raw/item['path']).resolve();assert target.is_relative_to(Path.cwd().resolve()) and not target.exists();target.parent.mkdir(parents=True,exist_ok=True);part=target.with_suffix(target.suffix+'.partial');assert not part.exists();r=dict(path=item['path'],url=item['url'],started_utc=datetime.now(timezone.utc).isoformat(),status='incomplete',received_bytes=0,raw_partial_path=part.relative_to(Path.cwd()).as_posix());receipts.append(r);dump(o/'receipts.json',receipts);redirect=Redirect();response=None
        try:
            request=urllib.request.Request(item['url'],headers={'User-Agent':'VoynichAI exact static-source qualification'})
            try:response=urllib.request.build_opener(redirect).open(request,timeout=30)
            except urllib.error.HTTPError as e:response=e
            with response,part.open('xb') as out:
                r['HTTP_status']=response.status;r['headers']=dict(response.headers)
                while True:
                    chunk=response.read(4096)
                    if not chunk:break
                    out.write(chunk);out.flush();r['received_bytes']+=len(chunk);total+=len(chunk)
                    if r['received_bytes']>p['maximum_bytes_each'] or total>p['maximum_total_bytes'] or time.monotonic()-start>p['maximum_seconds']:raise ValueError('Transfer cap; received bytes preserved')
            assert r['HTTP_status']==200,'HTTP source failure';data=part.read_bytes();digest=validate(data,item['size'],item['git_blob_sha1']);target.parent.resolve().relative_to(Path.cwd().resolve());assert not target.exists();part.rename(target);r.update(status='pass',raw_path=target.relative_to(Path.cwd()).as_posix(),sha256=digest,git_blob_sha1=item['git_blob_sha1'],redirects=redirect.count)
            if target.suffix=='.py':tree=ast.parse(data.decode('utf8'));r['static_AST_nodes']=sum(1 for n in ast.walk(tree));r['external_code_executed']=False
            dump(o/'receipts.json',receipts);print(dict(completed_file=item['path'],bytes=len(data)),flush=True)
        except BaseException as e:
            r.update(error=dict(type=type(e).__name__,message=str(e)),redirects=redirect.count,partial_sha256=sha(part) if part.exists() else None);dump(o/'receipts.json',receipts);raise
    status='pass'
except BaseException as e:dump(o/'failure.json',dict(type=type(e).__name__,message=str(e),completed=sum(r['status']=='pass' for r in receipts),attempted=len(receipts)));raise
finally:dump(o/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,total_received_bytes=total,requests=len(receipts),completed_files=sum(r['status']=='pass' for r in receipts),source_commit=p['selected_commit'],no_new_images_corpus_glosses_or_external_code_execution=True))
print(dict(status=status,requests=len(receipts),bytes=total))
