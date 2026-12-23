"""Independent actual-context Counter urn over backward conditional event rows."""
import math
from collections import Counter
import numpy as np
from src.statistics.word_budget_sampling import BudgetCensor

class Writer:
    def __init__(self,engine,mode):
        assert mode in ('LINE','WORD');self.engine=engine;self.mode=mode;self.g=engine.g;self.gs=tuple(engine.gs);self.ids={u:i for i,u in enumerate(self.gs)};self.previous=('<START>',' ',*self.gs)
    def score(self,line,k):return self.run(k,text=line)
    def sample(self,rng,k,cap=4096):return self.run(k,rng=rng,cap=cap)
    def run(self,k,text=None,rng=None,cap=4096):
        assert type(cap)is int and 1<=cap<=4096
        e=self.engine;e.ensure(k)
        if text is not None:assert isinstance(text,str) and len(text)<=cap and len(text.split(' '))==k and all(text.split(' ')) and set(text)<=set(self.gs)|{' '}
        first=e.rows.first*e.hs[k][0];first=first/math.fsum(first);counts=Counter();n=Counter();max_mass=0.;max_branch=0.;events=1
        def choose(p):
            cdf=np.cumsum(p);cdf[-1]=1.;return int(np.searchsorted(cdf,rng.random(),side='right'))
        b=self.ids[text[0]] if text is not None else choose(first);a=0;m=k;cursor=1;letters=[self.gs[b]];terms=[math.log(float(first[b]))]
        while True:
            base=e.probabilities(m,a,b);p=[float(x) for x in base];ctx=(self.previous[a],self.gs[b]);jumpctx=(self.gs[b],' ')
            for begin,end,key,enabled in [(0,self.g,ctx,True),(self.g,len(p),jumpctx,m>1 and self.mode=='LINE')]:
                if not enabled or not n[key]:continue
                old=math.fsum(float(x) for x in base[begin:end]);den=20+n[key]
                for offset,j in enumerate(range(begin,end)):p[j]=(20*float(base[j])+old*counts[key,self.gs[offset]])/den
                max_branch=max(max_branch,abs(math.fsum(p[begin:end])-old))
            max_mass=max(max_mass,abs(math.fsum(p)-1));assert max_mass<=1e-10 and max_branch<=1e-10 and min(p)>0
            if text is None:j=choose(p)
            elif cursor==len(text):assert m==1;j=self.g
            elif text[cursor]==' ':j=self.g+self.ids[text[cursor+1]]
            else:j=self.ids[text[cursor]]
            terms.append(math.log(p[j]));events+=1;before_length=len(letters)
            if j<self.g:
                counts[ctx,self.gs[j]]+=1;n[ctx]+=1;letters.append(self.gs[j]);a,b=b+2,j;cursor+=1
            elif m==1:
                line=''.join(letters)
                if text is not None:assert line==text
                return dict(line=line,k=k,conditional_log_probability=math.fsum(terms),events=events,max_row_mass_residual=max_mass,max_branch_mass_residual=max_branch)
            else:
                if self.mode=='WORD':counts.clear();n.clear()
                glyph=self.gs[j-self.g];counts[jumpctx,glyph]+=1;n[jumpctx]+=1;letters.extend([' ',glyph]);a,b=1,j-self.g;m-=1;cursor+=2
            if len(letters)>cap:raise BudgetCensor('reinforced_event_cap',k,''.join(letters[:before_length]))
