from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error,subprocess,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
p=load('data/metadata/E464_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E464/v1');o.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E464_reference_catalog');raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E464_capped_metadata'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 4 tests' in q.stderr
class Redirect(urllib.request.HTTPRedirectHandler):
    def __init__(self):self.count=0
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.count+=1
        if self.count>2 or not resource_allowed(p['url'],newurl):raise ValueError('Redirect outside fixed metadata resource')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
handler=Redirect();part=raw/'indic_contents.html.partial';target=raw/'indic_contents.html';r=dict(url=p['url'],started_utc=datetime.now(timezone.utc).isoformat(),status='incomplete',partial_path=part.as_posix());dump(o/'receipt.json',r)
try:
    req=urllib.request.Request(p['url'],headers={'User-Agent':'VoynichAI fixed public catalog metadata acquisition'})
    try:response=urllib.request.build_opener(handler).open(req,timeout=30)
    except urllib.error.HTTPError as e:response=e
    with response,part.open('xb') as output:r['HTTP_status']=response.status;r['headers']=dict(response.headers);copy_body(response,output,p['maximum_bytes'],start+90)
    r['received_bytes']=part.stat().st_size;assert r['HTTP_status']==200;mime=r['headers'].get('Content-Type',r['headers'].get('content-type','')).split(';')[0].lower();assert mime=='text/html';text=part.read_bytes().decode('utf8');assert 'Indic Manuscripts' in text;links=re.findall(r'href\s*=\s*[\"\']([^\"\']+)[\"\']',text,re.I);data_links=[v for v in links if '/Data/' in v];assert data_links,'No catalog item links';part.rename(target);r.update(status='pass_available_catalog',raw_path=target.as_posix(),sha256=sha(target),redirects=handler.count,item_link_count=len(data_links));dump(o/'structural_summary.json',dict(valid_utf8=True,has_collection_marker=True,catalog_item_link_count=len(data_links),no_item_selection_or_source_text=True));dump(o/'receipt.json',r)
except BaseException as e:r.update(error=dict(type=type(e).__name__,message=str(e)),received_bytes=part.stat().st_size if part.exists() else 0,partial_sha256=sha(part) if part.exists() else None,redirects=handler.count);dump(o/'receipt.json',r);raise
finally:dump(o/'summary.json',dict(status=r['status'],requests=1,received_bytes=r.get('received_bytes',0),body_seconds=time.monotonic()-start,manual_views=0,source_metadata_only=True))
print(load(o/'summary.json'))
