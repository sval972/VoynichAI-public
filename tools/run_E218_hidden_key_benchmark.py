from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.E218_hidden_key_helpers import initial_keys,solve,models
O=Path('results/E218/v1');reg=load('data/metadata/E218_preregistration.json')
for p,h in {**reg['code'],**reg['solver_inputs']}.items():assert sha(p)==h
freeze=load(O/'interface_freeze.json');assert sha(O/'requests.json')==freeze['request_sha256'] and sha(O/'letters.json')==freeze['letters_sha256']
assert not (O/'searches').exists();(O/'searches').mkdir();requests=load(O/'requests.json');letters=load(O/'letters.json');models_=models(load('results/E212/v2/context_weights.json'),letters);counts=load('results/E212/v2/context_counts.json');begin=time.perf_counter();completed=0
for index,r in enumerate(requests):
 starts=initial_keys(r,[counts[r['language']]['unigrams'][c] for c in letters])
 for arm in ('MATCHING','OTHER_LANGUAGE'):
  lang=r['language'] if arm=='MATCHING' else 'EN' if r['language']=='LA' else 'LA';a,b=models_[lang];result=solve(r,a,b,starts,100);dump(O/f'searches/{index:02d}_{arm}.json',serialize(dict(request_index=index,arm=arm,result=result)));completed+=1;dump(O/'progress.json',dict(completed_arms=completed,requests=len(requests),seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
  if time.perf_counter()-begin>3600:dump(O/'incomplete.json',dict(stage='search',completed_arms=completed,metrics_not_scored=True));sys.exit(2)
dump(O/'execution.json',dict(completed_arms=completed,restarts=completed*4,seconds=time.perf_counter()-begin,solver_never_read_truth_or_source_units=True,prior_exposed_FIT=True));print(load(O/'execution.json'),flush=True)