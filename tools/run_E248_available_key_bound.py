from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.run_E211_context_graph import serialize
from tools.run_E229_joint_key_parse import BOOK,profiles
from tools.E239_partial_key_helpers import partials,OBJECTIVES,SEARCH_SETTINGS
from src.statistics.compiled_channel_key import CompiledChannelKey
from src.statistics.compiled_length_channel_key import CompiledLengthChannelKey
from src.statistics.available_channel_key_bound import AvailableChannelKeyBound
O=Path('results/E248/v1');reg=load('data/metadata/E248_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();P={n:(u,v,t) for n,u,v,t in profiles()};ps=partials();begin=time.perf_counter();vectors=bounds=searches=0
for file in sorted(Path('results/E229/v1/units').glob('*.json')):
    old=load(file);u,v,t=P[old['profile']];args=(BOOK,u,v,F(*old['rate']),old['streams']);trigrams=t if old['order']==3 else None;g=CompiledChannelKey(*args,trigrams);b=AvailableChannelKeyBound(g);unrestricted=dict(bounds=serialize([b.evaluate(p) for p in ps]),searches=serialize([b.search(o,width=w,cap=c) for o in OBJECTIVES for w,c in SEARCH_SETTINGS]));bounds+=34;searches+=6
    previous=readgz(Path('results/E245/v1/units')/f"{old['index']:04d}.jsonl.gz")[0];rows=[];length_searches=None
    for r in previous['length_vectors']:
        g=CompiledLengthChannelKey(*args,r['lengths'],trigrams);b=AvailableChannelKeyBound(g);rows.append(dict(lengths=r['lengths'],bounds=serialize([b.evaluate(p) for p in ps])));vectors+=1;bounds+=34
        if r['lengths']==previous['fixed_search_lengths']:length_searches=serialize([b.search(o,width=w,cap=c) for o in OBJECTIVES for w,c in SEARCH_SETTINGS]);searches+=6
    assert length_searches is not None;savegz(O/'units'/f"{old['index']:04d}.jsonl.gz",[dict(index=old['index'],unrestricted=unrestricted,length_vectors=rows,fixed_search_lengths=previous['fixed_search_lengths'],supplied_length_searches=length_searches)])
    if (old['index']+1)%100==0:dump(O/'progress.json',dict(instances=old['index']+1,length_vectors=vectors,bound_records=bounds,searches=searches,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>1800:dump(O/'incomplete.json',dict(instances=old['index']+1,gates_not_scored=True));sys.exit(2)
assert (vectors,bounds,searches)==(21780,810900,24840);dump(O/'execution.json',dict(instances=2070,length_vectors=vectors,graph_variants=23850,bound_records=bounds,searches=searches,seconds=time.perf_counter()-begin,no_source_or_native=True));print(load(O/'execution.json'))
