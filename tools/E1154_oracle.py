"""Independent dense B-count contraction and original-row renaming audit."""
import math,itertools
import numpy as np
from src.statistics.productive_q_words import START,EOS
from tools.E1124_line_oracle import LineOracle

def materialize(a,b):
    law=LineOracle(a);gs=tuple(law.glyphs);units=(*gs,' ',START,EOS);ids={u:i for i,u in enumerate(units)};n=len(units);logs=np.zeros((n,n,n));cs=np.zeros((n,n,n));totalsA={u:0 for u in gs};totalsB={u:0 for u in gs}
    for context in itertools.product((*gs,' ',START),(*gs,' ')):
        for u,p in law.row(context).items():logs[ids[context[0]],ids[context[1]],ids[u]]=math.log(float(p))
    for u,p in law.first.items():logs[ids[START],ids[START],ids[u]]=math.log(float(p))
    for record in b['c2']:
        assert record['role']=='LINE';h=record['context']
        for u,k in record['counts'].items():
            assert type(k)is int and k>0;cs[ids[h[0]],ids[h[1]],ids[u]]+=k
            if u in totalsB:totalsB[u]+=k
    for record in a['c2']:
        for u,k in record['counts'].items():
            if u in totalsA:totalsA[u]+=k
    return logs,cs,gs,totalsA,totalsB

class DenseObjective:
    def __init__(self,logs,counts,g):self.logs=logs;self.counts=counts;self.g=g;self.pairs=list(itertools.combinations(range(g),2))
    def score(self,key):
        assert len(key)==self.g and all(type(i)is int for i in key) and sorted(key)==list(range(self.g));p=list(key)+[self.g,self.g+1,self.g+2];permuted=self.logs[np.ix_(p,p,p)];return float(np.sum(self.counts*permuted))
    def best(self,key):
        start=self.score(key);best=start;pair=None;nextkey=None
        for i,j in self.pairs:
            p=list(key);p[i],p[j]=p[j],p[i];s=self.score(p)
            if s-best>1e-8:best=s;pair=[i,j];nextkey=p
        return dict(pair=pair,key=nextkey,objective=best,improvement=best-start)
    def verify(self,run):
        trajectory=run['trajectory'];assert trajectory[0]['pair'] is None
        for i,node in enumerate(trajectory):
            assert abs(self.score(node['key'])-node['objective'])<=1e-8
            if i+1<len(trajectory):
                b=self.best(node['key']);next=trajectory[i+1];assert b['pair']==next['pair'] and b['key']==next['key'] and abs(b['objective']-next['objective'])<=1e-8
        b=self.best(trajectory[-1]['key']);assert b['pair']==run['terminal_best_neighbor']['pair'] and b['key']==run['terminal_best_neighbor']['key'];assert abs(b['objective']-run['terminal_best_neighbor']['objective'])<=1e-8;assert run['key']==trajectory[-1]['key'] and run['converged']==(b['pair']is None) and run['global_optimum_certified']is False
        return abs(self.score(run['key'])-run['objective'])

def remap(text,glyphs,key):
    assert sorted(key)==list(range(len(glyphs)));out=[]
    for u in text:
        if u==' ':out.append(u)
        else:out.append(glyphs[key[glyphs.index(u)]])
    return ''.join(out)
