from pathlib import Path
from fractions import Fraction as F
from itertools import product
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import BOOK,profiles,queries,serialize
from src.statistics.trigram_channel_graph import TrigramChannelGraph

def triples(name):
    return {p:F(1) if name=='uniform' else F(((i+2)*(j+3)*(k+5))%19+1,25) for (i,j,k),p in zip(product(range(2),repeat=3),product('ab',repeat=3))}

if __name__=='__main__':
    O=Path('results/E227/v1');reg=load('data/metadata/E227_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    assert not (O/'grid.json').exists();begin=time.perf_counter();rows=[];disabled=[];longs=[]
    for order in (2,3):
        for name,start,trans in profiles():
            tri=triples(name) if order==3 else None
            for rate in (F(0),F(3,100),F(1)):
                graph=TrigramChannelGraph(BOOK,start,trans,rate,tri)
                for i,tokens in enumerate(queries()):
                    rows.append(dict(order=order,profile=name,rate=serialize(rate),index=i,result=serialize(graph.parse(tokens))))
                    if len(rows)%100==0:dump(O/'progress.json',dict(cases=len(rows),seconds=time.perf_counter()-begin))
                    if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(cases=len(rows),gates_not_scored=True));sys.exit(2)
            graph=TrigramChannelGraph(BOOK,start,trans,F(3,100),tri,enabled=False)
            for i,tokens in enumerate(queries()):disabled.append(dict(order=order,profile=name,index=i,result=serialize(graph.parse(tokens))))
            graph=TrigramChannelGraph(BOOK,start,trans,F(3,100),tri)
            for n in (100,500):longs.append(dict(order=order,profile=name,length=n,result=serialize(graph.parse(['x'*n]))))
    assert len(rows)==5814 and len(disabled)==1938 and len(longs)==12
    dump(O/'grid.json',rows);dump(O/'disabled.json',disabled);dump(O/'long.json',longs)
    dump(O/'execution.json',dict(cases=5814,disabled=1938,long=12,seconds=time.perf_counter()-begin,no_corpus=True));print(load(O/'execution.json'))
