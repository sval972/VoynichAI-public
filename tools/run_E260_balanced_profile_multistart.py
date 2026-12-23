from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from src.statistics.compiled_length_channel_key import CompiledLengthChannelKey
from src.statistics.alternating_channel_key import search
O=Path('results/E260/v1');reg=load('data/metadata/E260_preregistration.json');freeze=load('data/metadata/E260_actual_starts_freeze.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
for n,k in (('requests.json','requests_sha256'),('old_starts.json','old_starts_sha256'),('common_new_starts.json','common_starts_sha256')):assert sha(O/n)==freeze[k]
assert not (O/'searches').exists();(O/'searches').mkdir();letters=load('results/E218/v1/letters.json');W={tuple(letters[i] for i in r['term']):F(*r['weight'])/23 for r in load('results/E221/v1/context_weights.json')['LA']['3']};requests=load(O/'requests.json');old=load(O/'old_starts.json');common=load(O/'common_new_starts.json');selections=[];total=0
for j,(index,r) in enumerate(zip(reg['request_indices'],requests)):
    g=CompiledLengthChannelKey(r['book'],{p[0]:v for p,v in W.items() if len(p)==1},{p:v for p,v in W.items() if len(p)==2},F(r['rate']),r['streams'],r['lengths'],{p:v for p,v in W.items() if len(p)==3});trials=[]
    for t,k in enumerate(old[j]+common):
        out=search(g,k,100);e=g.evaluate(out['key'],cache=False);row=dict(request_index=index,trial_index=t,kind='old_control' if t<4 else 'new_common_random',initial_key=k,result=serialize(out),endpoint=serialize(e));dump(O/'searches'/f'{index:02d}_{t:02d}.json',row);trials.append(row);total+=1;dump(O/'progress.json',dict(request_index=index,trials=t+1,total_trials=total,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
        if time.perf_counter()-begin>5400:dump(O/'incomplete.json',dict(request_index=index,trials=t+1,gates_not_scored=True));sys.exit(2)
    best=max(F(*t['result']['score']) for t in trials);winner=min((t for t in trials if F(*t['result']['score'])==best),key=lambda t:(tuple(t['result']['key']),t['trial_index']));selections.append(dict(request_index=index,chosen_trial_index=winner['trial_index'],chosen_kind=winner['kind'],selected_score=serialize(best),selected_key=winner['result']['key'],selected_records=winner['endpoint']['records']))
assert total==72;dump(O/'selections.json',selections);dump(O/'execution.json',dict(trials=72,new_trials=64,old_control_replays=8,seconds=time.perf_counter()-begin,no_native_or_truth_initialization=True));print(dict(status='generated',trials=72))
