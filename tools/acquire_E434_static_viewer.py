from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error,urllib.parse,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E434_static_viewer_refs import candidate_scripts,image_literals
p=load('data/metadata/E434_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E434/v1');o.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E434_static_viewer');raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[];total=0;status='incomplete'
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E434_static_viewer_refs'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 6 tests' in q.stderr
class Redirect(urllib.request.HTTPRedirectHandler):
    def __init__(self):self.count=0
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.count+=1;u=urllib.parse.urlsplit(newurl)
        if self.count>2 or u.scheme!='https' or u.netloc!='voynich-sh.netlify.app' or not u.path.endswith(('.html','.js')):raise ValueError('Unapproved static redirect')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def get(name,url,expected):
    global total
    assert len(receipts)<p['maximum_requests'] and time.monotonic()-start<p['maximum_seconds'];target=raw/name;partial=raw/(name+'.partial');assert not target.exists() and not partial.exists();r=dict(name=name,url=url,status='incomplete',bytes=0,partial_path=partial.as_posix());receipts.append(r);dump(o/'receipts.json',receipts);redirect=Redirect()
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded static image-frame provenance review'})
        try:response=urllib.request.build_opener(redirect).open(req,timeout=30)
        except urllib.error.HTTPError as e:response=e
        with response,partial.open('xb') as out:
            r['HTTP_status']=response.status;r['headers']=dict(response.headers)
            while True:
                chunk=response.read(4096)
                if not chunk:break
                out.write(chunk);out.flush();r['bytes']+=len(chunk);total+=len(chunk)
                if r['bytes']>p['maximum_bytes_each'] or total>p['maximum_total_bytes'] or time.monotonic()-start>p['maximum_seconds']:raise ValueError('Static resource cap; bytes preserved')
        assert r['HTTP_status']==200,'HTTP static resource failure';data=partial.read_bytes();source=data.decode('utf8');ctype=r['headers'].get('Content-Type',r['headers'].get('content-type','')).lower();assert ('html' in ctype) if expected=='html' else ('javascript' in ctype or 'ecmascript' in ctype or 'text/plain' in ctype);partial.rename(target);r.update(status='pass',raw_path=target.as_posix(),sha256=sha(target),redirects=redirect.count);dump(o/'receipts.json',receipts);return source
    except BaseException as e:r.update(error=dict(type=type(e).__name__,message=str(e)),redirects=redirect.count,partial_sha256=sha(partial) if partial.exists() else None);dump(o/'receipts.json',receipts);raise
try:
    html=get('document.html',p['source_url'],'html');refs=candidate_scripts(p['source_url'],html);dump(o/'resource_plan.json',dict(frozen_before_script_requests_utc=datetime.now(timezone.utc).isoformat(),HTML_sha256=sha(raw/'document.html'),base_url=p['source_url'],references=refs,HTML_literal_image_references=image_literals(html),no_image_or_corpus_request=True));scripts=[]
    for index,url in enumerate(refs['selected']):source=get('resource_'+str(index)+'.js',url,'js');scripts.append(dict(url=url,image_literals=image_literals(source)))
    dump(o/'image_reference_metadata.json',dict(HTML_image_refs=refs['HTML_image_references'],HTML_literal_image_refs=image_literals(html),script_literals=scripts,original_scan_checksum_crop_binding='UNKNOWN',resource_URLs_not_pixel_truth=True));status='pass'
except BaseException as e:dump(o/'failure.json',dict(type=type(e).__name__,message=str(e),requests=len(receipts)));raise
finally:dump(o/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,requests=len(receipts),total_received_bytes=total,no_browser_JavaScript_or_external_code_execution=True,no_image_table_API_corpus_gloss_requests=True))
print(dict(status=status,requests=len(receipts),bytes=total))
