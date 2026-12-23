from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
out=Path('results/LR065/v1');source='literature/raw/LR064/viewer_module.body';text=Path(source).read_text(encoding='utf8');specs=[('CLIENT_URL_CONFIG',r'rT=class',1),('API_ROOT_AGGREGATOR',r'JT=class',1),('API_OBJECT_DELEGATION',r'object\(e\)\{return new',2)];plan=out/'api_config_trace_selection_v2.json';assert not plan.exists();dump(plan,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_config_inspection=True,selections=specs,source=source,source_sha256=sha(source)));windows=[];counts={}
for label,pattern,limit in specs:
    matches=list(re.finditer(pattern,text));counts[label]=len(matches)
    for m in matches[:limit]:
        a=max(0,m.start()-160);b=min(len(text),a+1200);windows.append(dict(label=label,source=source,span=[a,b],match_offset=m.start(),text=text[a:b]))
assert load(out/'wrapper_trace_windows_v2.json')['total_additional_windows']+len(windows)<=32;target=out/'api_config_trace_windows_v2.json';assert not target.exists();dump(target,dict(counts=counts,windows=windows,total_additional_windows=load(out/'wrapper_trace_windows_v2.json')['total_additional_windows']+len(windows)));print(dict(counts=counts,windows=len(windows)))
