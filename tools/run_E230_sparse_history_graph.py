from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import BOOK,profiles,queries,serialize
from tools.run_E227_trigram_channel_graph import triples
from tools.E228_full_cipher_helpers import models
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph
O=Path('results/E230/v1');reg=load('data/metadata/E230_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'short.json').exists();begin=time.perf_counter();ps={name:(start,pair) for name,start,pair in profiles()};Q=queries();short=[];longs=[];source=[]
for kind,file in (('enabled','grid.json'),('disabled','disabled.json')):
    for index,z in enumerate(load('results/E227/v1/'+file)):
        start,pair=ps[z['profile']];tri=triples(z['profile']) if z['order']==3 else None;rate=F(*z['rate']) if kind=='enabled' else F(3,100)
        g=SparseTrigramChannelGraph(BOOK,start,pair,rate,tri,enabled=kind=='enabled');r=g.parse(Q[z['index']]);short.append(dict(kind=kind,index=index,result=serialize(r),reachability=g.last_reachability))
        if len(short)%200==0:dump(O/'progress.json',dict(stage='short',cases=len(short),seconds=time.perf_counter()-begin))
        if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(stage='short',gates_not_scored=True));sys.exit(2)
dump(O/'short.json',short)
for index,z in enumerate(load('results/E227/v1/long.json')):
    start,pair=ps[z['profile']];g=SparseTrigramChannelGraph(BOOK,start,pair,F(3,100),triples(z['profile']) if z['order']==3 else None);r=g.parse(['x'*z['length']]);longs.append(dict(index=index,result=serialize(r),reachability=g.last_reachability))
dump(O/'long.json',longs);oldmodels=models();graphs={key:SparseTrigramChannelGraph(g.reader.book,g.start,g.transition,g.rate,g.trigrams) for key,g in oldmodels.items()};cases={z['case_id']:z for z in load('results/E228/v1/cases.json')}
for file in sorted(Path('results/E228/v1/units').glob('*.json')):
    for old in load(file):
        g=graphs[old['candidate_model'],old['rate']];r=g.parse(old['result']['tokens']);e,n=g.edges(old['result']['tokens']);T=g.stream_mass(e,n,cases[old['case_id']]['truth']);source.append(dict(source_file=file.as_posix(),case_id=old['case_id'],arm=old['arm'],result=serialize(r),known_truth_weight=serialize(T),reachability=g.last_reachability))
    dump(O/'progress.json',dict(stage='source',outputs=len(source),seconds=time.perf_counter()-begin))
    if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(stage='source',gates_not_scored=True));sys.exit(2)
assert len(short)==7752 and len(longs)==12 and len(source)==64;dump(O/'source.json',source)
dump(O/'execution.json',dict(short=7752,long=12,source=64,source_factor_cache_entries=sum(len(g._exact_factor_cache) for g in graphs.values()),seconds=time.perf_counter()-begin));print(load(O/'execution.json'))
