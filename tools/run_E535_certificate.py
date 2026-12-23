from pathlib import Path
import sys,time,subprocess
from itertools import product,combinations
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.closed_lexicon_refinement import solve_closed
p=load('data/metadata/E535_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E535/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
test=subprocess.run([sys.executable,'-m','unittest','tests.test_closed_lexicon_refinement'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(test.stderr,encoding='utf8');assert test.returncode==0 and 'Ran 12 tests' in test.stderr
rows=[]
for family,max_length,subset_limit in [('ALL_BINARY_12',2,None),('SMALL_BINARY_123',3,2)]:
    universe=[''.join(w) for n in range(1,max_length+1) for w in product('ab',repeat=n)]
    sets=[list(s) for n in range(len(universe)+1 if subset_limit is None else subset_limit+1) for s in combinations(universe,n)]
    for qi,q in enumerate(sets):
        query=[''.join({'a':'x','b':'y'}[c] for c in w) for w in q]
        for di,d in enumerate(sets):rows.append(dict(family=family,query_set_index=qi,dictionary_set_index=di,queries=query,dictionary=d,result=solve_closed(query,d,p['permutation_cap'])))
assert len(rows)==p['toy_cases'];dump(o/'complete_finite_cases.json',rows)
full=[]
for identity in ['CANONICAL','HASH_00','HASH_01','HASH_02']:
    core=load(f'results/E534/v1/{identity}_solver_input.json');t=time.monotonic();result=solve_closed(core['queries'],core['dictionary'],p['permutation_cap']);dump(o/f'{identity}_certificate.json',result)
    full.append(dict(presentation=identity,status=result['status'],complete=result.get('complete'),search_status=result.get('search_status'),singleton_pairs=len(result.get('forced_singleton_pairs',[])),class_sizes=sorted(len(r['query_units']) for r in result.get('classes',[])),partition_bound=result.get('partition_bijection_bound'),solutions=len(result['keys']) if result.get('keys') is not None else None,rounds=len(result.get('rounds',[])),seconds=time.monotonic()-t))
dump(o/'summary.json',dict(status='execution_complete',toy_cases=len(rows),presentations=full,seconds=time.monotonic()-start,not_native_or_open_dictionary=True));print(full,flush=True)
