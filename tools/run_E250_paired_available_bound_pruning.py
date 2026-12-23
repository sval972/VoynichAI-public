from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.run_E211_context_graph import serialize
from tools.E240_three_cycle_helpers import graph,winner
from src.statistics.partial_channel_key_bound import PartialChannelKeyBound
from src.statistics.available_channel_key_bound import AvailableChannelKeyBound
O=Path('results/E250/v1');reg=load('data/metadata/E250_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'groups').exists();(O/'groups').mkdir();(O/'decisions').mkdir();letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');begin=time.perf_counter();timings=[];groupcount=0;old_missing=[]
for case in load('results/E240/v1/cases.json'):
    index=case['request_index'];g=graph(case,letters,export);baseline=F(*case['baseline_score']);rows=[r for f in sorted(Path('results/E240/v1/units').glob(f'{index:02d}_*.json')) for r in load(f)];assert len(rows)==3795;groups=defaultdict(list)
    for row in rows:groups[tuple(row['move']['indices'])].append(row)
    assert len(groups)==2024;t=time.perf_counter();old=PartialChannelKeyBound(g);old_init=time.perf_counter()-t;t=time.perf_counter();new=AvailableChannelKeyBound(g);new_init=time.perf_counter()-t;old_time=new_time=0.;block=[];decisions=[]
    for j,(positions,items) in enumerate(groups.items()):
        p=items[0]['partial_key'];assert all(r['partial_key']==p for r in items);new.factor_cache.clear()
        if j%2==0:
            t=time.perf_counter();before=old.evaluate(p);old_time+=time.perf_counter()-t;t=time.perf_counter();after=new.evaluate(p);new_time+=time.perf_counter()-t
        else:
            t=time.perf_counter();after=new.evaluate(p);new_time+=time.perf_counter()-t;t=time.perf_counter();before=old.evaluate(p);old_time+=time.perf_counter()-t
        assert all(r['upper_bound']==serialize(before['best_path_product']) for r in items);assert after['best_path_product']<=before['best_path_product'];skip=after['best_path_product']<=baseline;block.append(dict(group_index=j,positions=list(positions),partial_key=p,move_indices=[r['move_index'] for r in items],old_bound=serialize(before),new_bound=serialize(after)))
        for r in items:
            score=F(*r['full_score']) if r['full_score'] is not None else g.evaluate(r['key'],cache=False)['best_path_product']
            if r['full_score'] is None:old_missing.append(dict(request_index=index,move_index=r['move_index'],key=r['key'],full_score=serialize(score)))
            assert score<=after['best_path_product'];decisions.append(dict(move_index=r['move_index'],move=r['move'],key=r['key'],partial_key=p,old_pruned=r['pruned'],pruned=skip,full_score=None if skip else serialize(score),certified_original_full_score=serialize(score)))
        groupcount+=1
        if (j+1)%128==0 or j+1==len(groups):
            savegz(O/'groups'/f'{index:02d}_{j+1-len(block):04d}.jsonl.gz',block);block=[];dump(O/'progress.json',dict(request_index=index,groups=j+1,total_groups=groupcount,old_bound_seconds=old_time,new_bound_seconds=new_time,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
            if time.perf_counter()-begin>3600:dump(O/'incomplete.json',dict(request_index=index,groups=j+1,gates_not_scored=True));sys.exit(2)
    decisions.sort(key=lambda r:r['move_index']);savegz(O/'decisions'/f'{index:02d}.jsonl.gz',decisions);chosen=winner(decisions,baseline);oldchosen=winner(rows,baseline);assert (None if chosen is None else chosen['move_index'])==(None if oldchosen is None else oldchosen['move_index']);timings.append(dict(request_index=index,language=case['model'],unique_groups=2024,candidates=3795,old_constructor_seconds=old_init,new_constructor_seconds=new_init,old_bound_seconds=old_time,new_bound_seconds=new_time,old_pruned=sum(r['old_pruned'] for r in decisions),new_pruned=sum(r['pruned'] for r in decisions),chosen_move_index=None if chosen is None else chosen['move_index']))
assert groupcount==4048 and len(old_missing)==1;dump(O/'timings.json',timings);dump(O/'old_pruned_score_completion.json',old_missing);dump(O/'execution.json',dict(cases=2,unique_groups=4048,candidates=7590,seconds=time.perf_counter()-begin,no_full_reparse_benchmark=True,score_objective_legacy_unrestricted=True));print(load(O/'execution.json'))
