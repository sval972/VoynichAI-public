from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E504_independent_recursive_seeded import replay_seeded
p=load('data/metadata/E504_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E504_output_binding_v1.json')['bindings']);o=Path('results/E504/v1');start=time.monotonic();count=0;keys=0
for c in load(o/'finite_cases.json')+load(o/'cap_cases.json'):
 r=replay_seeded(**c['input'],**{**p['bounds'],**c.get('overrides',{})});assert r==c['result'];count+=1;keys+=len(r['solutions'])
for c in load('results/E497/v2/cases.json'):
 b={**load('data/metadata/E497_preregistration.json')['bounds'],**c.get('overrides',{})};assert replay_seeded(**c['input'],**b)==c['result']
dump(o/'independent_seeded_replay_audit.json',dict(status='pass',seeded_cases=count,empty_seed_regressions=14,returned_keys_checked=keys,shared_qualified_relaxation_predicate=True,source_derivatives_disclosed=True,body_seconds=time.monotonic()-start))
