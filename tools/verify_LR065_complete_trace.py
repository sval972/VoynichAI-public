from pathlib import Path
import sys,json,re,collections
from urllib.parse import urljoin,urlsplit
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/LR065_preregistration.json','data/metadata/LR065_window_amendment_v1.json','data/metadata/LR065_app_request_freeze.json','data/metadata/LR065_metadata_request_freeze.json','data/metadata/LR065_manifest_request_freeze.json','data/metadata/LR065_output_freeze.json']:verify_bindings(load(p)['bindings'])
for tag in ['LR065_EXPLICIT_APPLICATION_SOURCE','LR065_TRACED_OBJECT_METADATA','LR065_TRACED_MANIFEST_METADATA']:check_guard(tag)
out=Path('results/LR065/v1');receipts=[load(out/'application_source_receipt.json')]+[load(out/f'object_{i}_{kind}_receipt.json') for kind in ['metadata','manifest'] for i in range(2)];total=0
for r in receipts:
    body=Path(r['body_path']).read_bytes();assert len(body)==r['bytes']<=r['cap_bytes']==4*1024**2 and sha(r['body_path'])==r['sha256'];total+=len(body);assert r['status']=='COMPLETE' and r['http_status']==200
old=load('data/metadata/LR063_preregistration.json')['sources'];app=load('data/metadata/LR065_app_request_freeze.json');text=Path('literature/raw/LR064/viewer_module.body').read_text(encoding='utf8');start,end=app['import_span'];assert text[start:end]=='import(`./app.js`)' and urljoin(app['source_base'],app['literal_import'])==app['url']==receipts[0]['url']
files=['old_module_targeted_windows.json','unused_targeted_windows_v1.json','program_trace_windows_v2.json','wrapper_trace_windows_v2.json','api_config_trace_windows_v2.json'];windows=[]
for name in files:
    group=load(out/name)
    for w in group['windows']:
        source=w.get('source','literature/raw/LR064/viewer_module.body');body=Path(source).read_text(encoding='utf8');a,b=w['span'];assert body[a:b]==w['text'] and b-a<=1200;windows.append(w)
assert len(load(out/'old_module_targeted_windows.json')['windows'])+len(load(out/'unused_targeted_windows_v1.json')['windows'])==11;additional=sum(len(load(out/n)['windows']) for n in files[2:]);assert additional==13<=32
metadata=load(out/'object_metadata_summary.json');manifests=load(out/'manifest_metadata_summary.json');assert len(metadata['rows'])==len(manifests['rows'])==2;candidate_records=[]
for i,(m,n,source) in enumerate(zip(metadata['rows'],manifests['rows'],old)):
    assert m['request']['url']==source['url'] and m['request']['accept']=='application/json';obj=load(m['receipt']['body_path']);assert obj['id']==source['url'] and obj['manifest']==m['manifest_field'] and obj['manifest']['id']==m['manifest_uri']==n['request']['url'];assert n['request']['literal_field']==['manifest','id'] and n['request']['object_id']==source['id'];body=load(n['receipt']['body_path']);s=n['manifest'];assert s['id']==body.get('id',body.get('@id')) and s['context']==body.get('@context') and s['label']==body.get('label') and s['rights']==body.get('rights',body.get('license'));all_canvases=[]
    if 'sequences' in body:
        for si,seq in enumerate(body['sequences']):
            for ci,c in enumerate(seq.get('canvases',[])):all_canvases.append((['sequences',si,'canvases',ci],c))
    else:
        for ci,c in enumerate(body.get('items',[])):
            if c.get('type')=='Canvas':all_canvases.append((['items',ci],c))
    assert s['canvas_count']==len(all_canvases) and s['canvas_labels']==[dict(path=path,id=c.get('id',c.get('@id')),label=c.get('label')) for path,c in all_canvases]
    def labels(v):
        if isinstance(v,str):return [v]
        if isinstance(v,list):return sum((labels(x) for x in v),[])
        if isinstance(v,dict):return sum((labels(x) for x in v.values()),[])
        return []
    target=source['target_folio'];pattern=r'(?:f(?:ol(?:io)?)?\.?\s*)?0*'+str(target)+r'\s*r(?:ecto)?';matches=[dict(path=path,canvas=c) for path,c in all_canvases if any(re.fullmatch(pattern,label.strip().lower()) for label in labels(c.get('label')))];leaf=n['leaf_candidate'];assert matches==leaf['matches'] and len(matches)==1 and leaf['status']=='UNIQUE_LABEL_CANDIDATE' and not leaf['primary_text_confirmed'] and leaf['no_pixels_viewed'];candidate_records.append(dict(source=i,target_folio=target,canvas_path=matches[0]['path'],canvas_id=matches[0]['canvas'].get('id',matches[0]['canvas'].get('@id')),label=matches[0]['canvas'].get('label'),primary_text_confirmed=False))
dump(out/'independent_complete_trace_audit.json',dict(status='pass_metadata_manifest_and_leaf_route_readiness',P1=True,P2=True,P3=True,raw_GETs=5,bytes=total,source_windows_initial=11,source_windows_additional=additional,complete_manifests=2,candidates=candidate_records,shared_standard_JSON_URL_and_label_grammar=True,no_acquisition_application_import=True,source_pixels_viewed=0,no_shape_language_or_translation_claim=True));print(dict(status='AUDITED',GETs=5,bytes=total,candidates=candidate_records))
