"""Fresh unfamiliar Hamming-neighbor unions; exact reuse contributes zero."""
from fractions import Fraction as F
from hashlib import sha256
from math import inf,nextafter
import numpy as np
from tools import E1549_core as six,E1545 as probability
I=six.I;LABELS=six.LABELS;START=probability.science.old.prior.START;EOS=probability.science.old.prior.EOS

def factor(model,word,pos):
    if pos==0:return model.initial[word[0]]
    context=(START,word[0]) if pos==1 else tuple(word[pos-2:pos]);return model.row(context)[EOS if pos==len(word) else word[pos]]

class Engine:
    def __init__(self,profiles,vocabulary,audit,budget):
        self.profiles,self.V,self.audit,self.budget=profiles,set(vocabulary),audit,budget;self.alphabet=profiles.four.models['A'].alphabet;self.cache={};self.candidates=0
    def neighbors(self,parent):
        if parent in self.cache:return self.cache[parent]
        entries=[(j,parent[:j]+c+parent[j+1:]) for j in range(len(parent)) for c in self.alphabet if c!=parent[j] and parent[:j]+c+parent[j+1:] not in self.V];words=[w for j,w in entries];n=len(words);masses={};self.budget()
        for z in ('A','B'):
            model=self.profiles.four.models[z]
            if self.audit:
                p=I.exact([model.initial[w[0]] for w in words])
                for pos in reversed(range(1,len(parent)+1)):p=I.positive_mul(p,I.exact([factor(model,w,pos) for w in words]))
            else:
                p=(np.zeros(n),np.zeros(n));base_mass=I.exact(self.profiles.four.exact_masses(parent)[0 if z=='A' else 1])
                for j in range(len(parent)):
                    ids=[i for i,(k,w) in enumerate(entries) if k==j]
                    if not ids:continue
                    selected=[words[i] for i in ids];positions=range(j,min(j+2,len(parent))+1);den=F(1)
                    for pos in positions:den*=factor(model,parent,pos)
                    num=I.exact([F(1)]*len(ids))
                    for pos in positions:num=I.positive_mul(num,I.exact([factor(model,w,pos) for w in selected]))
                    values=I.positive_mul(base_mass,I.divide(num,I.exact(den)));p[0][ids],p[1][ids]=values
            assert p[0].shape==p[1].shape==(n,) and np.all(p[0]>=0) and np.all(p[0]<=p[1]);masses[z]=p
        record=dict(words=words,q=[int(w.startswith('q')) for w in words],masses=masses);self.cache[parent]=record;self.candidates+=n;return record

class Pool:
    def __init__(self,engine,page_history):
        self.engine,self.past=engine,page_history;self.active={};self.counts=[0,0];self.mass={z:[I.point(0.),I.point(0.)] for z in ('A','B')};self.line_seen=set()
    def add_parent(self,w):
        if w in self.line_seen:return
        self.line_seen.add(w);record=self.engine.neighbors(w)
        for i,candidate in enumerate(record['words']):
            if candidate in self.past or candidate in self.active:continue
            self.active[candidate]=record,i;h=record['q'][i];self.counts[h]+=1
            if not self.engine.audit:
                for z in ('A','B'):self.mass[z][h]=I.positive_add(self.mass[z][h],I.at(record['masses'][z],i))
    def observe(self,w):
        if w in self.active:
            record,i=self.active.pop(w);h=record['q'][i];self.counts[h]-=1
            if not self.engine.audit:
                for z in ('A','B'):
                    raw=I.sub(self.mass[z][h],I.at(record['masses'][z],i));assert float(raw[1])>=0;self.mass[z][h]=(np.maximum(0.,raw[0]),raw[1]) if self.counts[h] else I.point(0.)
        self.past.add(w);self.add_parent(w)
    def current_mass(self,h):
        if not self.engine.audit:return {z:self.mass[z][h] for z in ('A','B')}
        entries=[self.active[w] for w in sorted(self.active) if int(w.startswith('q'))==h];answer={}
        for z in ('A','B'):
            if not entries:answer[z]=I.point(0.);continue
            a=tuple(np.array([record['masses'][z][j][i] for record,i in entries]) for j in (0,1));answer[z]=I.positive_sum(a,0,False)
        return answer
    def caps(self,h):
        p=self.engine.profiles;m=self.current_mass(h);Q=I.positive_add(I.positive_mul(I.exact(p.four.prior),m['A']),I.positive_mul(I.exact(1-p.four.prior),m['B']));g=p.four.g0;nums={'G_A':m['A'],'G_B':m['B'],'L_A':I.positive_mul(Q,I.exact(g)),'L_B':I.positive_mul(Q,I.exact(1-g)),'C_A':I.positive_mul(m['A'],I.exact(F(1,2))),'C_B':I.positive_mul(m['B'],I.exact(F(1,2)))};bounds={z:min(1.,float(I.divide(nums[z],p.den[z][h])[1])) if nums[z][1]>0 else 0. for z in LABELS};assert all(0<=v<=1 for v in bounds.values());return bounds

def one_substitution(a,b):return len(a)==len(b) and sum(x!=y for x,y in zip(a,b,strict=True))==1

def tail(words,engine,page_history,budget,encode):
    assert words;history_before=sha256(encode(sorted(page_history))).hexdigest();pool=Pool(engine,page_history);pool.observe(words[0]);targets=[];events=0;upper=0.
    for pos,w in enumerate(words[1:],1):
        budget();h=int(w.startswith('q'));caps=pool.caps(h);up=max(caps.values())
        if engine.audit:event=int(w not in engine.V and w not in page_history and any(one_substitution(a,w) for a in pool.line_seen));assert event==int(w in pool.active)
        else:event=int(w in pool.active)
        events+=event
        if up:upper=nextafter(upper+up,inf)
        targets.append(dict(position=pos,current_q_given=h,event=event,eligible_candidates_given_q=pool.counts[h],component_upper=caps,six_upper=up));pool.observe(w)
    return dict(opportunities=len(words)-1,observed_innovation_events=events,upper_expected=upper,page_history_before_given_digest=history_before,page_history_after_digest=sha256(encode(sorted(page_history))).hexdigest(),targets=targets)
