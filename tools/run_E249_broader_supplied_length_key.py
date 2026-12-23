from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.E246_supplied_length_key_helpers import solve
O=Path('results/E249/v1');reg=load('data/metadata/E249_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'searches').exists();(O/'searches').mkdir();letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');fit=load('results/E212/v2/context_counts.json');W={m:{tuple(letters[i] for i in z['term']):F(*z['weight'])/23 for z in export[m]['3']} for m in ('LA','EN')};freq={m:[fit[m]['unigrams'][a] for a in letters] for m in ('LA','EN')};common=load(O/'common_random_starts.json');begin=time.perf_counter()
for i,r in enumerate(load(O/'requests.json')):
    out=solve(r,letters,W,freq,common[r['request_id']],100);dump(O/'searches'/f'{i:02d}.json',dict(request_index=i,result=serialize(out)));dump(O/'progress.json',dict(requests=i+1,trials=(i+1)*8,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>5400:dump(O/'incomplete.json',dict(requests=i+1,gates_not_scored=True));sys.exit(2)
dump(O/'execution.json',dict(requests=16,trials=128,seconds=time.perf_counter()-begin,extra_supplied_length=True,broader_adaptive_groups=True,no_native_or_fresh_heldout=True));print(load(O/'execution.json'))
