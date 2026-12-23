from pathlib import Path
from datetime import datetime,timezone
import sys,time,subprocess,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
from tools.E467_structured_metadata import read_metadata
p=load('data/metadata/E467_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E467/v1');o.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E467_reference_metadata');raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E464_capped_metadata','tests.test_E467_structured_metadata'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 9 tests' in q.stderr;receipts=[];cases=[]
class Redirect(urllib.request.HTTPRedirectHandler):
    def __init__(self,url):self.url=url;self.count=0
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.count+=1
        if self.count>2 or not resource_allowed(self.url,newurl):raise ValueError('Redirect outside fixed metadata item')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
for i,item in enumerate(p['selected']):
    part=raw/('case'+str(i)+'.xml.partial');target=raw/('case'+str(i)+'.xml');r=dict(case=i,source_ordinal=item['source_ordinal'],item_id=item['item_id_text'],url=item['tei_url'],status='incomplete',partial_path=part.as_posix(),started_utc=datetime.now(timezone.utc).isoformat());receipts.append(r);handler=Redirect(r['url']);metadata=None
    try:
        assert time.monotonic()-start<120,'Total cap before request'
        req=urllib.request.Request(r['url'],headers={'User-Agent':'VoynichAI fixed public manuscript catalog metadata acquisition'})
        try:response=urllib.request.build_opener(handler).open(req,timeout=30)
        except urllib.error.HTTPError as e:response=e
        with response,part.open('xb') as output:r['HTTP_status']=response.status;r['headers']=dict(response.headers);copy_body(response,output,p['maximum_each_bytes'],start+120)
        r['received_bytes']=part.stat().st_size;assert r['HTTP_status']==200;mime=r['headers'].get('Content-Type',r['headers'].get('content-type','')).split(';')[0].lower();assert mime in ['text/xml','application/xml','text/plain'];data=part.read_bytes();data.decode('utf8');metadata=read_metadata(data);part.rename(target);r.update(status='pass_source',raw_path=target.as_posix(),sha256=sha(target))
    except Exception as e:r.update(error=dict(type=type(e).__name__,message=str(e)),received_bytes=part.stat().st_size if part.exists() else 0,partial_sha256=sha(part) if part.exists() else None)
    r['redirects']=handler.count;cases.append(dict(case=i,source_ordinal=item['source_ordinal'],item_id=item['item_id_text'],status=r['status'],metadata=metadata));dump(o/'receipts.json',receipts);dump(o/'structured_cases.json',cases);print(dict(case=i,status=r['status'],ready=bool(metadata and metadata['metadata_comparator_ready'])),flush=True)
available=sum(r['status']=='pass_source' for r in receipts);ready=[r['case'] for r in cases if r['metadata'] and r['metadata']['metadata_comparator_ready']];dump(o/'summary.json',dict(status='pass_execution',selected_cases=len(p['selected']),available_sources=available,metadata_ready_cases=ready,P2='SUPPORTED_METADATA_COMPARATOR_AVAILABLE' if ready else 'NOT_READY',received_bytes=sum(r['received_bytes'] for r in receipts),body_seconds=time.monotonic()-start,manual_views=0,no_native_values_or_images=True));print(load(o/'summary.json'))
