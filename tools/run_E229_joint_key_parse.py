from pathlib import Path
from fractions import Fraction as F
from itertools import product,permutations
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from src.statistics.joint_channel_key import JointChannelKey
BOOK={'x':['a','b'],'y':['c'],'xx':['aa','b'],'xy':['ac']}
def questions():
    small=[''.join(p) for n in range(1,3) for p in product('xy',repeat=n)]
    Q=[[]]+[[''.join(p)] for n in range(1,6) for p in product('xy',repeat=n)]+[[a,b] for a in small for b in small]
    assert len(Q)==99
    return [[q] for q in Q]+[[a,b] for a in Q[:4] for b in Q[:4]]
def profiles():
    result=[]
    for name in ('uniform','a_favored','c_favored'):
        reverse=name=='c_favored';u={'a':F(1),'b':F(1),'c':F(1)} if name=='uniform' else dict(zip('abc',(F(1,2),F(1),F(2)) if reverse else (F(2),F(1),F(1,2))))
        pair={};triple={}
        for i,j in product(range(3),repeat=2):
            ii,jj=(2-i,2-j) if reverse else (i,j);pair['abc'[i],'abc'[j]]=F(1) if name=='uniform' else F(((ii+1)*(jj+2))%7+1,8)
        for i,j,k in product(range(3),repeat=3):
            ii,jj,kk=(2-i,2-j,2-k) if reverse else (i,j,k);triple['abc'[i],'abc'[j],'abc'[k]]=F(1) if name=='uniform' else F(((ii+2)*(jj+3)*(kk+5))%19+1,25)
        result.append((name,u,pair,triple))
    return result
if __name__=='__main__':
    O=Path('results/E229/v1');reg=load('data/metadata/E229_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    assert not (O/'units').exists();(O/'units').mkdir();begin=time.perf_counter();index=0;keys=list(permutations(range(3)));totalevals=totalsearches=proposals=0
    for order in (2,3):
        for name,start,pair,triple in profiles():
            for rate in (F(0),F(3,100),F(1)):
                for qi,streams in enumerate(questions()):
                    g=JointChannelKey(BOOK,start,pair,rate,streams,triple if order==3 else None);evaluations=[g.evaluate(k) for k in keys];searches={objective:[g.search(k,objective,20) for k in keys] for objective in ('total_mass','best_path_product')};globalsets={}
                    for objective in searches:
                        best=max(z[objective] for z in evaluations);globalsets[objective]=dict(score=best,keys=[z['key'] for z in evaluations if z[objective]==best]);proposals+=sum(t['proposals'] for t in searches[objective])
                    row=dict(index=index,order=order,profile=name,rate=serialize(rate),request_index=qi,streams=streams,key_evaluations=serialize(evaluations),searches=serialize(searches),global_optima=serialize(globalsets))
                    dump(O/'units'/f'{index:04d}.json',row);index+=1;totalevals+=6;totalsearches+=12
                    if index%100==0:dump(O/'progress.json',dict(instances=index,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
                    if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(instances=index,gates_not_scored=True));sys.exit(2)
    assert index==2070 and totalevals==12420 and totalsearches==24840
    dump(O/'execution.json',dict(instances=index,key_evaluations=totalevals,searches=totalsearches,proposal_evaluations=proposals,seconds=time.perf_counter()-begin,no_corpus=True));print(load(O/'execution.json'))
