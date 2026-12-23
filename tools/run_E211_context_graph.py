from pathlib import Path
from fractions import Fraction as F
from itertools import product
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.statistics.context_reading_graph import ContextReadingGraph,uniform_weights
BOOK={'x':['a','b'],'y':['b'],'xx':['aa','b'],'xy':['ab']}
def profiles():
 return [('uniform',*uniform_weights(BOOK)),('a_favored',{'a':F(2),'b':F(1,2)},{('a','a'):F(3,2),('a','b'):F(1,3),('b','a'):F(2,5),('b','b'):F(5,4)}),('b_favored',{'a':F(1,2),'b':F(2)},{('a','a'):F(5,4),('a','b'):F(2,5),('b','a'):F(1,3),('b','b'):F(3,2)})]
def queries():
 singles=[[]]+[[ ''.join(s)] for n in range(1,7) for s in product('xy',repeat=n)]
 small=[''.join(s) for n in range(1,4) for s in product('xy',repeat=n)]
 return singles+[[a,b] for a in small for b in small]
def serialize(x):
 if isinstance(x,F):return [x.numerator,x.denominator]
 if isinstance(x,dict):return {k:serialize(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [serialize(v) for v in x]
 return x
if __name__=='__main__':
 O=Path('results/E211/v1');r=load('data/metadata/E211_preregistration.json')
 for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
 assert sha(r['protocol'])==r['sha256'];assert not (O/'grid.json').exists()
 out=[dict(profile=name,index=i,result=serialize(ContextReadingGraph(BOOK,start,trans).parse(q))) for name,start,trans in profiles() for i,q in enumerate(queries())]
 assert len(out)==969;dump(O/'grid.json',out)
 m=ContextReadingGraph(BOOK,*uniform_weights(BOOK))
 dump(O/'long.json',[dict(length=n,result=serialize(m.parse(['x'*n]))) for n in (100,500)])
 demo=ContextReadingGraph({'x':['a'],'xx':['aa','b']},{'a':F(1),'b':F(3,2)},{(a,b):F(1) for a in 'ab' for b in 'ab'}).parse(['xx'])
 dump(O/'mode_counterexample.json',serialize(demo))
 print(dict(status='generated',grid=len(out)))
