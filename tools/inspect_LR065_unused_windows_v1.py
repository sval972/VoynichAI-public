from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR065_window_amendment_v1.json')['bindings']);p=Path('results/LR065/v1');old=load(p/'old_module_targeted_windows.json');assert len(old['windows'])==8;text=Path(old['source']).read_text(encoding='utf8');patterns=[('OBJECT_METHOD',r'\bobject\([^)]*\)\{',2),('APPLICATION_IMPORT',r'''import\((["'`])\./app\.js\1\)''',1)];windows=[];counts={}
for label,pattern,limit in patterns:
    matches=list(re.finditer(pattern,text));counts[label]=len(matches)
    for m in matches[:limit]:
        a=max(0,m.start()-160);b=min(len(text),a+1200);windows.append(dict(label=label,span=[a,b],match_offset=m.start(),text=text[a:b]))
assert len(old['windows'])+len(windows)<=12;dump(p/'unused_targeted_windows_v1.json',dict(outcome_informed_documentation_amendment=True,counts=counts,windows=windows,total_windows=len(old['windows'])+len(windows)));print(dict(counts=counts,windows=len(windows)))
