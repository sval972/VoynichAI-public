from pathlib import Path
import sys,json,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.LR065_bounded_get import get
p=load('data/metadata/LR065_manifest_request_freeze.json');verify_bindings(p['bindings']);rows=[]
def strings(v):
    if isinstance(v,str):return [v]
    if isinstance(v,list):return [s for x in v for s in strings(x)]
    if isinstance(v,dict):return [s for x in v.values() for s in strings(x)]
    return []
for req in p['requests']:
    i=req['source_index'];r=get(req['url'],req['accept'],f'object_{i}_manifest');row=dict(request=req,receipt=r,manifest=None,leaf_candidate=None)
    if r['status']=='COMPLETE':
        try:
            body=load(r['body_path']);canvases=[]
            if 'sequences' in body:
                for si,seq in enumerate(body['sequences']):
                    for ci,c in enumerate(seq.get('canvases',[])):canvases.append(dict(path=['sequences',si,'canvases',ci],canvas=c))
            else:
                for ci,c in enumerate(body.get('items',[])):
                    if c.get('type')=='Canvas':canvases.append(dict(path=['items',ci],canvas=c))
            pattern=r'(?:f(?:ol(?:io)?)?\.?\s*)?0*'+str(req['target_folio'])+r'\s*r(?:ecto)?';matches=[c for c in canvases if any(re.fullmatch(pattern,s.strip().lower()) for s in strings(c['canvas'].get('label')))];row['manifest']=dict(id=body.get('id',body.get('@id')),type=body.get('type',body.get('@type')),context=body.get('@context'),label=body.get('label'),rights=body.get('rights',body.get('license')),canvas_count=len(canvases),canvas_labels=[dict(path=c['path'],id=c['canvas'].get('id',c['canvas'].get('@id')),label=c['canvas'].get('label')) for c in canvases]);row['leaf_candidate']=dict(status='UNIQUE_LABEL_CANDIDATE' if len(matches)==1 else 'ABSENT' if not matches else 'AMBIGUOUS',matches=matches,primary_text_confirmed=False,no_pixels_viewed=True)
        except Exception as error:row['parse_error']=dict(type=type(error).__name__,message=str(error))
    rows.append(row);print(dict(source=i,status=r['status'],bytes=r['bytes'],canvases=row['manifest']['canvas_count'] if row['manifest'] else None,leaf=row['leaf_candidate']['status'] if row['leaf_candidate'] else None),flush=True)
dump(Path('results/LR065/v1/manifest_metadata_summary.json'),dict(rows=rows,no_images=True,no_script_or_language_inference=True))
