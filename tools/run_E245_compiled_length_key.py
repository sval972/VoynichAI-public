from pathlib import Path
from fractions import Fraction as F
from itertools import product,permutations
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.run_E211_context_graph import serialize
from tools.run_E229_joint_key_parse import BOOK,profiles
from src.statistics.compiled_length_channel_key import CompiledLengthChannelKey
from src.statistics.alternating_channel_key import search
O=Path('results/E245/v1');reg=load('data/metadata/E245_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();P={name:(u,v,t) for name,u,v,t in profiles()};keys=list(permutations(range(3)));begin=time.perf_counter();vectors=evaluations=fullsearches=alternations=0
def graph(old,lengths,scale=F(1)):
    u,v,t=P[old['profile']]
    return CompiledLengthChannelKey(BOOK,{a:w*scale for a,w in u.items()},{p:w*scale for p,w in v.items()},F(*old['rate']),old['streams'],lengths,{p:w*scale for p,w in t.items()} if old['order']==3 else None)
for file in sorted(Path('results/E229/v1/units').glob('*.json')):
    old=load(file);rows=[]
    for L in product(*(range(2*sum(map(len,s))+2) for s in old['streams'])):
        g=graph(old,L);ee=[g.evaluate(k,cache=False) for k in keys];scaled=graph(old,L,F(1,23)).evaluate(keys[0],cache=False);rows.append(dict(lengths=list(L),evaluations=serialize(ee),scaled_identity=serialize(scaled),length_state_counts=g.length_state_counts));vectors+=1;evaluations+=6
    chosen=[sum(map(len,s)) for s in old['streams']];g=graph(old,chosen);full={obj:[g.search(k,obj,20) for k in keys] for obj in ('total_mass','best_path_product')};alt=[search(g,k,20) for k in keys];fullsearches+=12;alternations+=6
    savegz(O/'units'/f"{old['index']:04d}.jsonl.gz",[dict(index=old['index'],length_vectors=rows,fixed_search_lengths=chosen,full_searches=serialize(full),alternations=serialize(alt))])
    if (old['index']+1)%100==0:dump(O/'progress.json',dict(instances=old['index']+1,length_vectors=vectors,key_evaluations=evaluations,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>600:dump(O/'incomplete.json',dict(instances=old['index']+1,gates_not_scored=True));sys.exit(2)
long=[]
for order in (2,3):
    for name in P:
        old=dict(order=order,profile=name,rate=[3,100],streams=[['x'*100]]);g=graph(old,[100]);long.append(dict(order=order,profile=name,lengths=[100],streams=old['streams'],evaluations=serialize([g.evaluate(k,cache=False) for k in keys]),scaled_identity=serialize(graph(old,[100],F(1,23)).evaluate(keys[0],cache=False)),length_state_counts=g.length_state_counts))
        if time.perf_counter()-begin>600:dump(O/'long_incomplete.json',dict(long_cases=len(long),gates_not_scored=True));sys.exit(2)
dump(O/'long.json',long);dump(O/'execution.json',dict(instances=2070,length_vectors=vectors,key_evaluations=evaluations,full_searches=fullsearches,alternations=alternations,long_cases=6,long_key_evaluations=36,seconds=time.perf_counter()-begin,no_source_or_native_text=True));print(load(O/'execution.json'))
