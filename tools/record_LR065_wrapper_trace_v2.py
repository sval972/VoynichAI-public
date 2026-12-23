from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
out=Path('results/LR065/v1');source='literature/raw/LR064/viewer_module.body';text=Path(source).read_text(encoding='utf8');specs=[('API_CONSTRUCTOR',r'function YT\(',1),('API_CONSTRUCTOR_ALT',r'class YT\b',1),('API_AGGREGATOR_DECL',r'YT\s*=\s*class',1),('OBJECT_WRAPPER',r'OT=class',1)];plan=out/'wrapper_trace_selection_v2.json';assert not plan.exists();dump(plan,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_wrapper_inspection=True,selections=specs,source=source,source_sha256=sha(source)));windows=[];counts={}
for label,pattern,limit in specs:
    matches=list(re.finditer(pattern,text));counts[label]=len(matches)
    for m in matches[:limit]:
        a=max(0,m.start()-160);b=min(len(text),a+1200);windows.append(dict(label=label,source=source,span=[a,b],match_offset=m.start(),text=text[a:b]))
assert load(out/'program_trace_windows_v2.json')['windows_used']+len(windows)<=32;target=out/'wrapper_trace_windows_v2.json';assert not target.exists();dump(target,dict(counts=counts,windows=windows,total_additional_windows=load(out/'program_trace_windows_v2.json')['windows_used']+len(windows)));print(dict(counts=counts,windows=len(windows)))
