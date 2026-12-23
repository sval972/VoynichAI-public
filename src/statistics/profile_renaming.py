"""Fixed-symbol profile transfer; bounded local search, not global decipherment."""
import math,itertools
import numpy as np
from src.statistics.productive_q_words import START,EOS
from src.statistics.eligible_line import FrozenRows

def validate(key,g):
    if not isinstance(key,(list,tuple)) or len(key)!=g or any(type(i)is not int for i in key) or set(key)!=set(range(g)):raise ValueError('Complete literal glyph bijection')
    return tuple(key)

def table(law,gs):
    gs=tuple(gs);us=(*gs,' ',START,EOS);ix={u:j for j,u in enumerate(us)};n=len(us);logs=np.zeros((n,n,n));exact={}
    for a in (*gs,' ',START):
        for b in (*gs,' '):
            for u,p in law.row((a,b)).items():logs[ix[a],ix[b],ix[u]]=math.log(float(p));exact[ix[a],ix[b],ix[u]]=str(p)
    for u,p in law.first.items():logs[ix[START],ix[START],ix[u]]=math.log(float(p));exact[ix[START],ix[START],ix[u]]=str(p)
    return logs,exact

def counts(snapshot,gs):
    us=(*gs,' ',START,EOS);ix={u:j for j,u in enumerate(us)};terms=[];weights=[];totals={u:0 for u in gs}
    for r in snapshot['c2']:
        if r['role']!='LINE':raise ValueError('Original LINE profile only')
        a,b=r['context']
        for u,c in sorted(r['counts'].items()):
            if type(c)is not int or c<=0:raise ValueError('Original positive integer event counts')
            terms.append((ix[a],ix[b],ix[u]));weights.append(c)
            if u in totals:totals[u]+=c
    return np.array(terms,dtype=np.int64),np.array(weights,dtype=np.float64),totals

class Objective:
    def __init__(self,logs,terms,weights,g):self.logs=logs;self.terms=terms;self.weights=weights;self.g=g;self.pairs=list(itertools.combinations(range(g),2))
    def score(self,key):
        key=validate(key,self.g);p=np.array((*key,self.g,self.g+1,self.g+2),dtype=np.int64);t=p[self.terms];return float(np.sum(self.weights*self.logs[t[:,0],t[:,1],t[:,2]]))
    def best(self,key):
        current=self.score(key);best=current;chosen=None;newkey=None
        for a,b in self.pairs:
            new=list(key);new[a],new[b]=new[b],new[a];v=self.score(new)
            if v>best+1e-8:best=v;chosen=[a,b];newkey=new
        return dict(pair=chosen,key=newkey,objective=best,improvement=best-current)
    def search(self,key,cap=50):
        key=list(validate(key,self.g));trajectory=[dict(key=key[:],objective=self.score(key),pair=None)]
        for j in range(cap):
            best=self.best(key)
            if best['pair'] is None:break
            key=best['key'];trajectory.append(dict(key=key[:],objective=best['objective'],pair=best['pair']))
        terminal=self.best(key)
        return dict(key=key,objective=self.score(key),converged=terminal['pair'] is None,cap=cap,trajectory=trajectory,terminal_best_neighbor=terminal,global_optimum_certified=False)

def fit(a,b):
    law=FrozenRows(a);gs=tuple(law.glyphs);logs,exact=table(law,gs);terms,weights,bt=counts(b,gs);_,_,at=counts(a,gs);ar=sorted(range(len(gs)),key=lambda j:(-at[gs[j]],gs[j]));br=sorted(range(len(gs)),key=lambda j:(-bt[gs[j]],gs[j]));rank=[None]*len(gs)
    for i,j in zip(br,ar):rank[i]=j
    obj=Objective(logs,terms,weights,len(gs));runs=[dict(start=name,**obj.search(key)) for name,key in [('IDENTITY',list(range(len(gs)))),('FREQUENCY_RANK',rank)]]
    selected=min(runs,key=lambda r:(-r['objective'],r['key']));return dict(glyphs=list(gs),selected_key=selected['key'],selected_objective=selected['objective'],runs=runs,all_converged=all(r['converged'] for r in runs),event_count=int(weights.sum()),contexts=len(b['c2']),new_profile_fit=False,global_optimum_certified=False)

def mapped(text,gs,key):
    validate(key,len(gs));d={u:gs[key[i]] for i,u in enumerate(gs)}
    if set(text)-set(gs)-{' '}:raise ValueError('Original glyph/SPACE support')
    return ''.join(' ' if u==' ' else d[u] for u in text)
