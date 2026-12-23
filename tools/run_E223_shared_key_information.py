from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.E222_trigram_search_helpers import models
from tools.E223_shared_key_helpers import solve
O=Path('results/E223/v1');reg=load('data/metadata/E223_preregistration.json')
for p,h in {**reg['code'],**reg['solver_inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
freeze=load(O/'interface_freeze.json')
assert sha(O/'requests.json')==freeze['request_sha256'] and sha(O/'initial_keys.json')==freeze['starts_sha256']
assert not (O/'searches').exists();(O/'searches').mkdir();requests=load(O/'requests.json');starts=load(O/'initial_keys.json');weights=models(load('results/E221/v1/context_weights.json'));begin=time.perf_counter();completed=0
for i,r in enumerate(requests):
    for arm in ('MATCHING','OTHER_LANGUAGE'):
        lang=r['language'] if arm=='MATCHING' else ('EN' if r['language']=='LA' else 'LA');result=solve(r,weights[lang],starts[r['request_id']],100)
        dump(O/f'searches/{i:02d}_{arm}.json',serialize(dict(request_index=i,arm=arm,result=result)));completed+=1
        dump(O/'progress.json',dict(completed_arms=completed,requests=32,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
        if time.perf_counter()-begin>3600:dump(O/'incomplete.json',dict(completed_arms=completed,metrics_not_scored=True));sys.exit(2)
dump(O/'execution.json',dict(completed_arms=completed,restarts=completed*4,seconds=time.perf_counter()-begin,solver_never_read_truth_or_source_units=True,same_four_starts_short_and_pooled=True,prior_exposed_FIT=True));print(load(O/'execution.json'),flush=True)
