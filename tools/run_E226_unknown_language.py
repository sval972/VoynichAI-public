from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.E222_trigram_search_helpers import models
from tools.E226_unknown_language_helpers import solve
O=Path('results/E226/v1');reg=load('data/metadata/E226_preregistration.json')
for p,h in {**reg['code'],**reg['solver_inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
freeze=load(O/'interface_freeze.json');assert sha(O/'requests.json')==freeze['request_sha256'] and sha(O/'common_random_starts.json')==freeze['common_random_sha256']
assert not (O/'searches').exists();(O/'searches').mkdir();requests=load(O/'requests.json');common=load(O/'common_random_starts.json');letters=load('results/E218/v1/letters.json');fit=load('results/E212/v2/context_counts.json');weights=models(load('results/E221/v1/context_weights.json'));freq={m:[fit[m]['unigrams'][c] for c in letters] for m in ('LA','EN')};begin=time.perf_counter()
for i,r in enumerate(requests):
    result=solve(r,weights,freq,common[r['request_id']],100);dump(O/f'searches/{i:02d}.json',serialize(dict(request_index=i,result=result)))
    dump(O/'progress.json',dict(completed_requests=i+1,requests=16,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>3600:dump(O/'incomplete.json',dict(completed_requests=i+1,metrics_not_scored=True));sys.exit(2)
dump(O/'execution.json',dict(requests=16,restarts=128,seconds=time.perf_counter()-begin,source_language_truth_ledger_and_old_true_frequency_starts_not_read=True,closed_two_model_comparison=True));print(load(O/'execution.json'),flush=True)
