from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import BOOK,profiles,queries,serialize
from tools.run_E227_trigram_channel_graph import triples
from src.statistics.length_conditioned_channel_graph import LengthConditionedChannelGraph
O=Path('results/E241/v1');reg=load('data/metadata/E241_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();P={name:(u,v) for name,u,v in profiles()};Q=queries();old=load('results/E227/v1/grid.json')+load('results/E227/v1/disabled.json');begin=time.perf_counter();graphs={};chunk=[]
for i,z in enumerate(old):
    enabled=i<5814;rate=F(*z['rate']) if enabled else F(3,100);name=z['profile'];order=z['order'];u,v=P[name];t=triples(name) if order==3 else None;results=[]
    for scale in (F(1),F(1,23)):
        k=(enabled,rate,name,order,scale)
        if k not in graphs:graphs[k]=LengthConditionedChannelGraph(BOOK,{a:w*scale for a,w in u.items()},{p:w*scale for p,w in v.items()},rate,None if t is None else {p:w*scale for p,w in t.items()},enabled=enabled)
        results.append(dict(scale=serialize(scale),spectrum=serialize(graphs[k].spectrum(Q[z['index']]))))
    chunk.append(dict(index=i,results=results))
    if (i+1)%200==0 or i+1==len(old):
        first=i+1-len(chunk);dump(O/'units'/f'{first:04d}.json',chunk);chunk=[];dump(O/'progress.json',dict(queries=i+1,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
        if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(queries=i+1,gates_not_scored=True));sys.exit(2)
longs=[]
for order in (2,3):
    for name,(u,v) in P.items():
        g=LengthConditionedChannelGraph(BOOK,u,v,F(3,100),triples(name) if order==3 else None);longs.append(dict(order=order,profile=name,length=100,spectrum=serialize(g.spectrum(['x'*100])),states=g.last_length_states));dump(O/'long_progress.json',dict(spectra=len(longs),seconds=time.perf_counter()-begin))
        if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(long_spectra=len(longs),gates_not_scored=True));sys.exit(2)
dump(O/'long.json',longs);dump(O/'execution.json',dict(queries=7752,short_spectra=15504,long_spectra=6,seconds=time.perf_counter()-begin,no_source_or_native=True));print(load(O/'execution.json'))
