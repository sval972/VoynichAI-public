from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlsplit
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
p=load('results/LR065/v1/object_metadata_summary.json');requests=[]
for i,row in enumerate(p['rows']):
    assert row['receipt']['status']=='COMPLETE' and row['object_record_id']==row['request']['url'];metadata=load(row['receipt']['body_path']);url=metadata['manifest']['id'];assert url==row['manifest_uri'];parts=urlsplit(url);assert parts.scheme=='https' and parts.hostname=='iiif.bodleian.ox.ac.uk' and not parts.username and not parts.password
    requests.append(dict(source_index=i,url=url,accept='application/ld+json;profile="http://iiif.io/api/presentation/3/context.json"',object_metadata_path=row['receipt']['body_path'],literal_field=['manifest','id'],object_id=row['request']['object_id'],target_folio=2 if i==0 else 1))
paths=['tools/freeze_LR065_manifest_requests.py','tools/run_LR065_manifest_metadata.py','tools/LR065_bounded_get.py','results/LR065/v1/object_metadata_summary.json','data/metadata/LR065_metadata_request_freeze.json']+[r['object_metadata_path'] for r in requests];target=Path('data/metadata/LR065_manifest_request_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_manifest_GETs=True,requests=requests,bindings={s:sha(s) for s in paths},no_images=True))
