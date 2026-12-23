from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.E240_three_cycle_helpers import moves,apply,partial,prunable,winner,graph
from src.statistics.partial_channel_key_bound import PartialChannelKeyBound
O=Path('results/E240/v1');reg=load('data/metadata/E240_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
amend=load('data/metadata/E240_execution_amendment_v2.json')
for p,h in amend['code'].items():assert sha(p)==h
snapshot=load(O/'resume_snapshot_v2.json')
for p,h in snapshot['hashes'].items():assert sha(p)==h
assert not (O/'execution_v2.json').exists();letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');begin=time.perf_counter();M=moves(23)
for case in load(O/'cases.json'):
    index=case['request_index'];g=graph(case,letters,export);bound=PartialChannelKeyBound(g);key=case['initial_key'];baseline=g.evaluate(key,cache=False);score=baseline['best_path_product'];assert serialize(score)==case['baseline_score'];basepath=O/f'baseline_{index:02d}.json'
    if basepath.exists():assert load(basepath)==serialize(baseline)
    else:dump(basepath,serialize(baseline))
    rows=[]
    for file in sorted((O/'units').glob(f'{index:02d}_*.json')):
        block=load(file);assert int(file.stem.split('_')[1])==len(rows);rows.extend(block)
    retained=len(rows)
    for i,row in enumerate(rows):assert row['move_index']==i and row['move']==M[i] and row['key']==apply(key,M[i]) and row['partial_key']==partial(key,M[i])
    for i,m in enumerate(M):
        if i<retained:continue
        new=apply(key,m);p=partial(key,m);upper=bound.evaluate(p)['best_path_product'];skip=prunable(upper,score);s=None if skip else g.evaluate(new,cache=False)['best_path_product'];assert s is None or s<=upper
        rows.append(dict(move_index=i,move=m,key=new,partial_key=p,upper_bound=serialize(upper),pruned=skip,full_score=None if skip else serialize(s)))
        if (i+1)%128==0 or i+1==len(M):
            first=((i)//128)*128;path=O/'units'/f'{index:02d}_{first:04d}.json';assert not path.exists();dump(path,rows[first:i+1]);dump(O/'progress_v2.json',dict(request_index=index,moves=i+1,seconds=time.perf_counter()-begin));print(load(O/'progress_v2.json'),flush=True)
            if time.perf_counter()-begin>3600:dump(O/'incomplete_v2.json',dict(request_index=index,moves=i+1,gates_not_scored=True));sys.exit(2)
    chosen=winner(rows,score);selected=None if chosen is None else g.evaluate(chosen['key'],cache=False);selection=dict(chosen_move_index=None if chosen is None else chosen['move_index'],selected=None if selected is None else serialize(selected));path=O/f'selection_{index:02d}.json'
    if path.exists():assert load(path)==selection
    else:dump(path,selection)
for p,h in snapshot['hashes'].items():assert sha(p)==h
dump(O/'execution_v2.json',dict(cases=2,moves=7590,seconds=time.perf_counter()-begin,one_neighborhood_only=True));print(load(O/'execution_v2.json'))
