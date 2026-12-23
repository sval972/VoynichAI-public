from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E387_interval_reader import compose
reg=load('data/metadata/E387_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E387/cases');assert not R.exists();R.mkdir(parents=True)
source=load('results/E385/v1/source_pixel_ledgers.json');cases=[]
for threshold in reg['thresholds']:
    ledger=source[str(threshold)];w,h=ledger['band_size'];d={e['label']:e for e in ledger['entries']};labels=list(d)
    for i,label in enumerate(labels):
        for family,word,gap in [('single',[label],0),('repeat_gap4',[label,label],4),('next_gap0',[label,labels[(i+1)%len(labels)]],0)]:
            points,places=compose([[(p%w,p//w) for p in d[k]['pixels']] for k in word],gap)
            cases.append(dict(id=f't{threshold}_{family}_{label}',threshold=threshold,family=family,supplied_sequence=word,gap=gap,points=[list(p) for p in points],placements=places,source_refs=[dict(label=k,threshold=threshold,pixels=d[k]['pixels'],component_indices=[c['source_list_index'] for c in d[k]['components']]) for k in word]))
assert len(cases)==207
p=R/'positive_cases.jsonl.gz'
with gzip.open(p,'wt',encoding='utf8',newline='\n') as f:
    for c in cases:f.write(json.dumps(c,ensure_ascii=False,separators=(',',':'))+'\n')
freeze=Path('data/metadata/E387_case_freeze.json');assert not freeze.exists()
dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p.as_posix():sha(p)},positive_cases=len(cases),identities=labels,construction_public_not_blind=True,expected_spelling_not_decoder_input=True));print(dict(positive_cases=len(cases),sha256=sha(p)))
