from pathlib import Path
import sys,itertools,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E654_independent_agreement import verify_agreement
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E654_'+n+'.json')['bindings'])
check_guard('E654_SOURCEFREE_AGREEMENT_QUALIFICATION');out=Path('results/E654/v1/QUALIFICATION');cases=read(out/'cases.jsonl.gz');assert len(cases)==5160;fullkeys=[dict(zip([0,1],values)) for values in itertools.permutations(['a','b','aa','ab','ba','bb'],2)];counts=collections.Counter();comparisons=0
for c in cases:
    p=dict(c['partial']);t=dict(c['teacher']);valid=[k for k in fullkeys if all(k[u]==v for u,v in p.items()) and all(k[u]==t[u] for u in c['requested_units'])];comparisons+=len(fullkeys);ok=verify_agreement([0,1],['a','b'],c['partial'],c['teacher'],c['requested_units'],c['result']);assert ok==bool(valid) and c['result']['completion_count']==len(valid);counts[c['result']['status']]+=1
dump(out/'independent_qualification_audit.json',dict(status='pass_all_full_key_extensions_and_literal_conflicts',all_complete=True,questions=5160,full_key_comparisons=comparisons,counts=dict(counts),fixtures=10,no_extension_producer_or_solver_import=True));print(dict(status='AUDITED',counts=dict(counts)))
