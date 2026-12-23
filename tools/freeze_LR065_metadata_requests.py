from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
old=load('data/metadata/LR063_preregistration.json');paths=['tools/freeze_LR065_metadata_requests.py','tools/run_LR065_object_metadata.py','tools/LR065_bounded_get.py','data/metadata/LR065_preregistration.json','data/metadata/LR065_app_request_freeze.json','results/LR065/v1/old_module_targeted_windows.json','results/LR065/v1/program_trace_windows_v2.json','results/LR065/v1/wrapper_trace_windows_v2.json','results/LR065/v1/api_config_trace_windows_v2.json','literature/raw/LR064/viewer_module.body','literature/raw/LR065/application_source.body']
windows=[w for path in paths if path.endswith('windows.json') or path.endswith('windows_v2.json') for w in load(path).get('windows',[])];text='\n'.join(w['text'] for w in windows);assert all(t in text for t in ['hostname:`digital.bodleian.ox.ac.uk`','this.path=t||`/objects`','objectsUrl(e){return this.baseUrl+this.path+`/`+e+`/`}','Accept:`application/json`','e.apiClient.object(n.objectId)','manifestId:e.getManifest().getId()','this.originalData.manifest','return this.originalData.id','lA=sA.length>=2'])
requests=[]
for s in old['sources']:
    url='https://digital.bodleian.ox.ac.uk/objects/'+s['id']+'/';assert url==s['url'];requests.append(dict(object_id=s['id'],url=url,accept='application/json',construction='Production HS -> rT/JT -> NT default /objects + UUID from pathname, inherited iT GET Accept application/json',manifest_field=['manifest','id']))
target=Path('data/metadata/LR065_metadata_request_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_metadata_GETs=True,requests=requests,source_trace_windows=windows,bindings={s:sha(s) for s in paths},no_credentials_or_query_suffix=True))
