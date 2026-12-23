from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR065_app_request_freeze.json')['bindings']);out=Path('results/LR065/v1');target=out/'program_trace_windows_v2.json';assert not target.exists();assert load(out/'application_source_receipt.json')['status']=='COMPLETE'
specs=[('OLD_API_AGGREGATOR','literature/raw/LR064/viewer_module.body',r'YT=class',1),('OLD_API_CONFIG','literature/raw/LR064/viewer_module.body',r'HS=',1),('OLD_OBJECT_URL','literature/raw/LR064/viewer_module.body',r'objectsUrl\(e\)\{',2),('OLD_ROOT_OBJECT_ATTRIBUTE','literature/raw/LR064/viewer_module.body',r'dataset\.objectId',1),('OLD_ROOT_OBJECT_VARIABLE','literature/raw/LR064/viewer_module.body',r'lA=',1),('OLD_MANIFEST_WRAPPER','literature/raw/LR064/viewer_module.body',r'mT=class',1),('APP_OBJECT_LOADING','literature/raw/LR065/application_source.body',r'getObject',2),('APP_MANIFEST_LOADING','literature/raw/LR065/application_source.body',r'getManifest',2)]
plan=out/'program_trace_selection_v2.json';assert not plan.exists();sources=sorted(set(s for _,s,_,_ in specs));dump(plan,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_selected_source_window_inspection=True,selections=[dict(label=label,source=source,pattern=pattern,max_hits=limit) for label,source,pattern,limit in specs],bindings={s:sha(s) for s in sources},no_source_execution=True));windows=[];counts={}
for label,source,pattern,limit in specs:
    text=Path(source).read_text(encoding='utf8');matches=list(re.finditer(pattern,text));counts[label]=len(matches)
    for match in matches[:limit]:
        a=max(0,match.start()-160);b=min(len(text),a+1200);windows.append(dict(label=label,source=source,span=[a,b],match_offset=match.start(),text=text[a:b]))
assert len(windows)<=32;dump(target,dict(counts=counts,windows=windows,additional_window_budget=32,windows_used=len(windows)));print(dict(counts=counts,windows=len(windows)))
