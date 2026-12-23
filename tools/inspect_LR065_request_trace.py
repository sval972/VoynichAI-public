from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/LR065_preregistration.json');verify_bindings(p['bindings']);out=Path('results/LR065/v1');out.mkdir(parents=True,exist_ok=False);text=Path('literature/raw/LR064/viewer_module.body').read_text(encoding='utf8');windows=[];counts={};seen=set()
for term in p['terms']:
    matches=list(re.finditer(re.escape(term),text));counts[term]=len(matches)
    for match in matches[:2]:
        start=max(0,match.start()-160);end=min(len(text),start+1200)
        if (start,end) in seen:continue
        seen.add((start,end));windows.append(dict(term=term,match_offset=match.start(),span=[start,end],text=text[start:end]))
assert len(windows)<=12;dump(out/'old_module_targeted_windows.json',dict(source='literature/raw/LR064/viewer_module.body',counts=counts,windows=windows,source_code_inert=True));print(dict(windows=len(windows),counts=counts))
