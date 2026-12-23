"""Independent LM-only suffix formula using the already qualified prior oracle."""
from fractions import Fraction as F
from math import log
from tools.E1112_word_oracle import OraclePrior,S,END
class LMOracle:
    def __init__(self,snapshot):
        self.p=OraclePrior(snapshot['prior'],'q');self.m_M=self.p.mass('ALL',True)
        assert str(self.m_M)==snapshot['first_q_mass']
        units,probs=self.p.first('ALL');self.m_L=sum((p for u,p in zip(units,probs) if u=='q'),F(0))
        self.first={u:log(float(p)) for u,p in zip(units,probs)};self.cache={};self.targets={None:self.m_M}
        counts={r['previous_y']:r['counts'] for r in snapshot['qcounts']}
        for b in (False,True):
            c=counts.get(b,{});target=(c.get('1',0)+20*self.m_M)/(sum(c.values())+20)
            assert str(target)==snapshot['adjusted_q'][str(b)];self.targets[b]=target
    def row(self,state):
        state=tuple(state)
        if state not in self.cache:self.cache[state]={u:log(float(p)) for u,p in zip(self.p.options,self.p.vector('ALL',state))}
        return self.cache[state]
    def weights(self,s):
        n=len(s);prefix=[0.]*(n+1)
        for t in range(n):prefix[t+1]=prefix[t]+(self.row(s[t-2:t])[s[t]] if t>=2 else 0.)
        out=[]
        for j in range(n):
            target=self.targets[None if not j else s[j-1]=='y'];factor=target/self.m_L if s[j]=='q' else (1-target)/(1-self.m_L);row=[]
            for i in range(j+1,n+1):
                p=self.first[s[j]]
                if i-j>1:p+=self.row((S,s[j]))[s[j+1]]+prefix[i]-prefix[j+2]
                p+=self.row((S,s[j]) if i-j==1 else s[i-2:i])[END]+log(float(factor));row.append(p)
            out.append(row)
        return out
    def snapshot(self):return dict(first_q_LM=str(self.m_L),first_q_MIX=str(self.m_M),target_q={str(b):str(p) for b,p in self.targets.items()},original_prior_counts_exact=True,empirical_spelling_removed=True,q_event_masses_matched=True)
