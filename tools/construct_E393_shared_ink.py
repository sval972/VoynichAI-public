from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E393_shared_ink import compose_pair,split_obstruction
reg=load('data/metadata/E393_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E393/cases');assert not R.exists();R.mkdir(parents=True);source=load('results/E385/v1/source_pixel_ledgers.json')['130'];w,h=source['band_size'];entries=source['entries'];cases=[]
for i,e in enumerate(entries):
    nxt=entries[(i+1)%len(entries)]
    for overlap in reg['overlaps']:
        parts=[[(p%w,p//w) for p in x['pixels']] for x in [e,nxt]];d=compose_pair(parts,overlap);d.update(id=f'overlap{overlap}_{e["label"]}',supplied_sequence=[e['label'],nxt['label']],source_refs=[dict(label=x['label'],pixels=x['pixels'],component_indices=[c['source_list_index'] for c in x['components']]) for x in [e,nxt]],obstruction=split_obstruction(d['layers']));cases.append(d)
p=R/'cases.jsonl.gz'
with gzip.open(p,'wt',encoding='utf8',newline='\n') as f:
    for c in cases:f.write(json.dumps(c,separators=(',',':'))+'\n')
assert len(cases)==69;freeze=Path('data/metadata/E393_case_freeze.json');assert not freeze.exists();dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p.as_posix():sha(p)},cases=69,public_not_blind=True,construction_truth_not_native_truth=True));print(dict(cases=len(cases),sha256=sha(p)))
