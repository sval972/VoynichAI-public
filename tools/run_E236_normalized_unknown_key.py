from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.E233_unknown_key_full_cipher_helpers import solve
from tools.E236_normalized_key_helpers import scale_weights
O=Path('results/E236/v1');reg=load('data/metadata/E236_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
for name in ('requests.json','common_random_starts.json'):assert sha(O/name)==sha(Path('results/E233/v1')/name)
assert not (O/'searches').exists();(O/'searches').mkdir();letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');fit=load('results/E212/v2/context_counts.json');w={m:{tuple(letters[i] for i in z['term']):F(*z['weight']) for z in export[m]['3']} for m in ('LA','EN')};weights=scale_weights(w);freq={m:[fit[m]['unigrams'][a] for a in letters] for m in ('LA','EN')};common=load(O/'common_random_starts.json');begin=time.perf_counter()
for i,r in enumerate(load(O/'requests.json')):
    result=solve(r,letters,weights,freq,common[r['request_id']],100);dump(O/'searches'/f'{i:02d}.json',dict(request_index=i,result=serialize(result)));dump(O/'progress.json',dict(completed_requests=i+1,restarts=(i+1)*8,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>3600:dump(O/'incomplete.json',dict(completed_requests=i+1,metrics_not_scored=True));sys.exit(2)
dump(O/'execution.json',dict(requests=32,restarts=256,seconds=time.perf_counter()-begin,only_character_factor_changed=[1,23],same_source_requests_and_starts=True,source_truth_not_solver_input=True));print(load(O/'execution.json'))
