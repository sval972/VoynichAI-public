from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.LR065_bounded_get import get
p=load('data/metadata/LR065_metadata_request_freeze.json');verify_bindings(p['bindings']);rows=[]
for i,request in enumerate(p['requests']):
    r=get(request['url'],request['accept'],f'object_{i}_metadata');row=dict(request=request,receipt=r,manifest_uri=None)
    if r['status']=='COMPLETE':
        try:
            body=json.loads(Path(r['body_path']).read_bytes());row['json_type']=type(body).__name__;row['object_record_id']=body.get('id');row['manifest_field']=body.get('manifest');row['manifest_uri']=body['manifest']['id'] if isinstance(body.get('manifest'),dict) and isinstance(body['manifest'].get('id'),str) else None
        except Exception as error:row['json_parse_error']=dict(type=type(error).__name__,message=str(error))
    rows.append(row);print(dict(source=i,status=r['status'],bytes=r['bytes'],manifest=row['manifest_uri']),flush=True)
dump(Path('results/LR065/v1/object_metadata_summary.json'),dict(rows=rows,no_manifest_GETs_yet=True,no_images=True))
