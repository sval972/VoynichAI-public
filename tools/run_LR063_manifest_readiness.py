from pathlib import Path
from datetime import datetime,timezone
import sys,json,io,unittest,urllib.request,urllib.error,re,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.literal_manifest_routes import manifest_routes
p=load('data/metadata/LR063_preregistration.json');verify_bindings(p['bindings']);out=Path('results/LR063/v1');out.mkdir(parents=True,exist_ok=False);raw=Path('literature/raw/LR063');raw.mkdir(exist_ok=False);s=io.StringIO();t=unittest.TextTestRunner(stream=s,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_literal_manifest_routes'));(out/'fixtures.stderr.txt').write_text(s.getvalue(),encoding='utf8');assert t.wasSuccessful() and t.testsRun==9
def get(url,name,cap):
    body=bytearray();receipt=dict(url=url,started_utc=datetime.now(timezone.utc).isoformat(),cap_bytes=cap);target=raw/(name+'.body')
    try:
        try:response=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Accept':'application/ld+json,application/json,text/html;q=0.9,*/*;q=0.1'}),timeout=30)
        except urllib.error.HTTPError as error:response=error
        with response:
            receipt.update(http_status=response.status,final_url=response.geturl(),headers=dict(response.headers));complete=False
            while len(body)<cap:
                chunk=response.read(min(65536,cap-len(body)))
                if not chunk:complete=True;break
                body.extend(chunk)
            receipt['status']='COMPLETE' if complete and response.status==200 else 'HTTP_ERROR' if response.status!=200 else 'CAPPED'
    except Exception as error:receipt.update(status='REQUEST_ERROR',error_type=type(error).__name__,error=str(error))
    target.write_bytes(body);receipt.update(body_path=target.as_posix(),bytes=len(body),sha256=sha(target),finished_utc=datetime.now(timezone.utc).isoformat());dump(out/(name+'_receipt.json'),receipt);return receipt,bytes(body)
records=[]
for i,source in enumerate(p['sources']):
    receipt,body=get(source['url'],f'case_{i}_html',2*1024**2);record=dict(source=source,html_receipt=receipt,route=None,manifest_receipt=None,manifest_summary=None,leaf_candidate=None)
    if receipt['status']=='COMPLETE':
        text=body.decode('utf8');route=manifest_routes(text,receipt['final_url']);record['route']=route
        if route['status']=='UNIQUE':
            mr,mb=get(route['distinct_urls'][0],f'case_{i}_manifest',4*1024**2);record['manifest_receipt']=mr
            if mr['status']=='COMPLETE':
                try:
                    manifest=json.loads(mb);canvases=[]
                    if 'sequences' in manifest:
                        for si,sequence in enumerate(manifest['sequences']):
                            for ci,c in enumerate(sequence.get('canvases',[])):canvases.append(dict(path=['sequences',si,'canvases',ci],canvas=c))
                    else:
                        for ci,c in enumerate(manifest.get('items',[])):
                            if c.get('type')=='Canvas':canvases.append(dict(path=['items',ci],canvas=c))
                    def texts(value):
                        if isinstance(value,str):return [value]
                        if isinstance(value,list):return [s for v in value for s in texts(v)]
                        if isinstance(value,dict):return [s for v in value.values() for s in texts(v)]
                        return []
                    pattern=r'(?:f(?:ol(?:io)?)?\.?\s*)?0*'+str(source['target_folio'])+r'\s*r(?:ecto)?';matches=[c for c in canvases if any(re.fullmatch(pattern,label.strip().lower()) for label in texts(c['canvas'].get('label')))];record['manifest_summary']=dict(id=manifest.get('id',manifest.get('@id')),type=manifest.get('type',manifest.get('@type')),context=manifest.get('@context'),label=manifest.get('label'),rights=manifest.get('rights',manifest.get('license')),canvas_count=len(canvases),canvas_labels=[dict(path=c['path'],id=c['canvas'].get('id',c['canvas'].get('@id')),label=c['canvas'].get('label')) for c in canvases]);record['leaf_candidate']=dict(status='UNIQUE_LABEL_CANDIDATE' if len(matches)==1 else 'ABSENT' if not matches else 'AMBIGUOUS',matches=matches,primary_text_confirmed=False,no_source_pixels_viewed=True)
                except Exception as error:record['manifest_parse_error']=dict(type=type(error).__name__,message=str(error))
    records.append(record);dump(out/'progress.json',dict(completed=len(records),sources=2));print(dict(source=i,html=receipt['status'],routes=record['route']['status'] if record['route'] else None,manifest=record['manifest_receipt']['status'] if record['manifest_receipt'] else None),flush=True)
dump(out/'summary.json',dict(status='BOUNDED_SOURCE_READINESS_COMPLETE',records=records,source_pixels_viewed=0,image_requests=0,no_script_or_language_inference=True))
