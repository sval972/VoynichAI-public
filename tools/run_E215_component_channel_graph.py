from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import BOOK,profiles,queries,serialize
from src.statistics.component_channel_graph import ComponentChannelGraph
if __name__=='__main__':
 O=Path('results/E215/v1');r=load('data/metadata/E215_preregistration.json')
 for p,h in {**r['code'],**r['inputs']}.items():assert sha(p)==h
 assert sha(r['protocol'])==r['sha256'] and not (O/'grid.json').exists()
 rows=[];disabled=[];begin=time.perf_counter()
 for name,start,trans in profiles():
  for rate in (F(0),F(3,100),F(1)):
   graph=ComponentChannelGraph(BOOK,start,trans,rate)
   for i,tokens in enumerate(queries()):
    rows.append(dict(profile=name,rate=serialize(rate),index=i,result=serialize(graph.parse(tokens))))
    if len(rows)%100==0:dump(O/'progress.json',dict(cases=len(rows),seconds=time.perf_counter()-begin))
    if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(stage='grid',cases=len(rows),gates_not_scored=True));sys.exit(2)
  graph=ComponentChannelGraph(BOOK,start,trans,F(3,100),enabled=False)
  for i,tokens in enumerate(queries()):disabled.append(dict(profile=name,index=i,result=serialize(graph.parse(tokens))))
 assert len(rows)==2907 and len(disabled)==969;dump(O/'grid.json',rows);dump(O/'disabled.json',disabled)
 graph=ComponentChannelGraph(BOOK,*profiles()[0][1:],F(3,100));dump(O/'long.json',[dict(length=n,result=serialize(graph.parse(['x'*n]))) for n in (100,500)])
 dump(O/'execution.json',dict(cases=2907,disabled=969,long=2,seconds=time.perf_counter()-begin,no_corpus=True));print(load(O/'execution.json'))