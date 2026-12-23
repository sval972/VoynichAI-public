from pathlib import Path
import sys,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E474_affix_capacity import solve
p=load('data/metadata/E474_preregistration.json');verify_bindings(p['bindings'])
o=Path('results/E474/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E474_affix_capacity'],capture_output=True,text=True)
(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 9 tests' in q.stderr
rows=load(p['source_ledger']);split=load('data/metadata/folio_split.json')
assert len(rows)==194 and all(split[r['physical_group']]['split']=='train' for r in rows)
qualified=load('results/E469/v1/capacity_inventory.json')['qualified_ledger'];assert len(qualified)==99
panels={name:[r['literal_label'] for r in qualified if r['page']==name] for name in sorted({r['page'] for r in qualified})}
r=solve(panels,p['maximum_search_nodes']);dump(o/'complete_affix_search.json',r)
dump(o/'summary.json',dict(status='pass_execution',panels=8,qualified=99,
 option_counts={k:len(v) for k,v in r['panel_options'].items()},
 search_nodes=r['search_nodes'],search_censored=r['search_censored'],
 complete_minimum=r['complete_minimum'],witness_upper_bound=r['valid_witness_upper_bound'],
 capacities=r['capacity_status'],
 P2='SUPPORTED_NARROW_MODEL_REFUTED' if r['capacity_status']['31'].startswith('REFUTED_') else
 'FAIL_PREDICTION' if r['capacity_status']['31']=='NOT_REFUTED_WITNESS' else 'UNKNOWN_CENSORED',
 body_seconds=time.monotonic()-start,no_semantic_values=True))
print(load(o/'summary.json'))
