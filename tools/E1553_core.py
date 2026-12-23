"""Directed sufficient-count enclosures for all coherent binary line refits."""
from collections import Counter
from fractions import Fraction as F
from math import inf,nextafter
import numpy as np
from tools import E1539_interval as I,E1551 as previous,E1547_core as lex
S=previous.science.old.prior.START;EOS=previous.science.old.prior.EOS

def interval(lo,hi):
    assert lo<=hi
    return I.exact(lo)[0],I.exact(hi)[1]

def simplex(rows):
    answer={}
    for c,p in rows.items():
        others=[v for k,v in rows.items() if k!=c];total=lex.sum_intervals(others,True);complement=I.sub(I.point(1.),total);lo=max(0.,float(p[0]),float(complement[0]));hi=min(1.,float(p[1]),float(complement[1]));assert lo<=hi;answer[c]=I.point(lo)[0],I.point(hi)[1]
    return answer

def features(words,audit):
    out=Counter();wordcounts=Counter(words)
    iterable=((w,n) for w,n in sorted(wordcounts.items(),reverse=True)) if audit else ((w,1) for w in words)
    for w,n in iterable:
        out['W',]+=n;out['Wq' if w.startswith('q') else 'Wn',]+=n;out['word',w]+=n
        stream=(S,S,*w,EOS)
        for x,y,g in zip(stream,stream[1:],stream[2:]):
            out['zero',g]+=n;out['one',y,g]+=n;out['two',x,y,g]+=n;out['N0',]+=n;out['N1',y]+=n;out['N2',x,y]+=n
    return out

def ranges(paired,audit):
    lower=Counter();upper=Counter()
    for aa,bb in (reversed(paired) if audit else paired):
        a,b=features(aa,audit),features(bb,audit)
        for k in sorted(a.keys()|b.keys()):
            if audit:lo,hi=sorted([a[k],b[k]])
            else:lo,hi=min(a[k],b[k]),max(a[k],b[k])
            lower[k]+=lo;upper[k]+=hi
    return dict(lower=lower,upper=upper)

def bounds(d,k):return d['lower'][k],d['upper'][k]

class Productive:
    def __init__(self,common,selected,alphabet,audit):
        self.common,self.selected,self.alphabet,self.audit=common,selected,tuple(alphabet),audit;self.options=(*self.alphabet,EOS);self.rows={};self.words={};raw=self.row((S,S));mass=lex.sum_intervals([raw[c] for c in self.alphabet],audit);self.initial={c:I.divide(raw[c],mass) for c in self.alphabet};self.initial=simplex(self.initial);q=self.initial['q'];self.q=[I.sub(I.point(1.),q),q]
        assert all(float(x[0])>0 for x in self.q)
    def row(self,context):
        if context not in self.rows:
            C,Z=self.common,self.selected;lo0,hi0=bounds(C,('N0',));lo1,hi1=bounds(C,('N1',context[-1]));lo2,hi2=bounds(Z,('N2',*context));rr={}
            for u in self.options:
                a,b=bounds(C,('zero',u));p0lo,p0hi=F(10*a+1,10*hi0+len(self.options)),F(10*b+1,10*lo0+len(self.options));a,b=bounds(C,('one',context[-1],u));p1lo,p1hi=(a+20*p0lo)/(hi1+20),(b+20*p0hi)/(lo1+20);a,b=bounds(Z,('two',*context,u));rr[u]=interval((a+20*p1lo)/(hi2+20),(b+20*p1hi)/(lo2+20))
            self.rows[context]=simplex(rr)
        return self.rows[context]
    def mass(self,w):
        if w not in self.words:
            p=self.initial[w[0]];state=(S,w[0])
            for u in (*w[1:],EOS):p=I.positive_mul(p,self.row(state)[u]);state=state[-1],u
            self.words[w]=p
        return self.words[w]

def gate(r,g):
    return interval(lex.gate(r[0],F.from_float(float(g[0]))) if g[0]>0 else F(),lex.gate(r[1],F.from_float(float(g[1]))) if g[1]<1 else F(1))

class Six:
    def __init__(self,paired,labels,fold,alphabet,audit,budget):
        self.audit=audit;self.cache={}
        training=[p for p in paired if p[0]['fold']!=fold];self.groups={z:sorted({a['group'] for a,b in training if labels[a['group']]==z}) for z in ('A','B')};self.pi=F(len(self.groups['A'])+1,sum(map(len,self.groups.values()))+2);self.fitting_loci=[a['locus'] for a,b in training];assert all(a['fold']!=fold and b['fold']!=fold for a,b in training)
        tails=lambda rows:[(a['line'].split(' ')[1:],b['line'].split(' ')[1:]) for a,b in rows];self.common=ranges(tails(training),audit);self.classes={z:ranges(tails([p for p in training if labels[p[0]['group']]==z]),audit) for z in ('A','B')};self.models={z:Productive(self.common,c,alphabet,audit) for z,c in self.classes.items()};self.vocab=sorted({k[1] for c in self.classes.values() for k in c['upper'] if k[0]=='word' and c['upper'][k]>0});self.ratios={w:(F(2*self.classes['A']['lower']['word',w]+1,2*self.classes['B']['upper']['word',w]+1),F(2*self.classes['A']['upper']['word',w]+1,2*self.classes['B']['lower']['word',w]+1)) for w in self.vocab};self.Qq=[self.mix(*(self.models[z].q[h] for z in ('A','B'))) for h in (0,1)];self.Qs={}
        for w in self.vocab:budget();self.Qs[w]=self.mix(*(self.models[z].mass(w) for z in ('A','B')))
        self.root=self.root_bounds(budget);self.den={};self.record=dict(root_interval=I.pack(self.root),fitting_groups=self.groups,prior_exact=str(self.pi),fitting_loci=self.fitting_loci,vocabulary=len(self.vocab),word_total_intervals={z:bounds(c,('W',)) for z,c in self.classes.items()})
        for z in ('A','B'):
            self.den['G_'+z]=self.models[z].q
            c=self.classes[z];tot=bounds(c,('W',));assert tot[0]>0;qs=[]
            for h in (0,1):
                n=bounds(c,('Wq' if h else 'Wn',));emp=interval(F(n[0],tot[1]),F(n[1],tot[0]));qs.append(I.positive_mul(I.positive_add(self.models[z].q[h],emp),I.exact(F(1,2))))
            self.den['C_'+z]=qs
        for label in ('L_A','L_B'):
            ds=[]
            for h in (0,1):
                known=[w for w in self.vocab if w.startswith('q')==bool(h)];masses=[self.Qs[w] for w in known];knownQ=lex.sum_intervals(masses,audit);raw=I.sub(self.Qq[h],knownQ);remaining=(np.maximum(0.,raw[0]),np.minimum(self.Qq[h][1],raw[1]));assert remaining[0]<=remaining[1];gg=self.root if label=='L_A' else I.sub(I.point(1.),self.root);positive=I.positive_add(lex.sum_intervals([self.mass(label,w) for w in known],audit),I.positive_mul(remaining,gg));signed=I.mul(self.Qq[h],gg)
                for w in (reversed(known) if audit else known):signed=I.add(signed,I.mul(self.Qs[w],I.sub(self.gate(w,label),gg)))
                lo=max(0.,float(positive[0]),float(signed[0]));hi=min(float(self.Qq[h][1]),float(positive[1]),float(signed[1]));assert 0<lo<=hi,'UNASSESSABLE_ENCLOSURE_Q_DENOMINATOR';ds.append((np.array(lo),np.array(hi)))
            self.den[label]=ds
        self.record['denominators']={k:[I.pack(x) for x in d] for k,d in self.den.items()}
    def mix(self,a,b):return I.positive_add(I.positive_mul(I.exact(self.pi),a),I.positive_mul(I.exact(1-self.pi),b))
    def gate(self,w,label):
        a=gate(self.ratios.get(w,(F(1),F(1))),self.root)
        return a if label=='L_A' else I.sub(I.point(1.),a)
    def average(self,g):
        gg=I.exact(g);value=gg
        for w in (reversed(self.vocab) if self.audit else self.vocab):value=I.add(value,I.mul(self.Qs[w],I.sub(gate(self.ratios[w],gg),gg)))
        return value
    def root_bounds(self,budget):
        ends=[]
        for upper in (False,True):
            lo,hi=F(),F(1)
            for _ in range(24):
                budget();mid=(lo+hi)/2;m=self.average(mid)
                if upper:
                    if F.from_float(float(m[0]))>self.pi:hi=mid
                    else:lo=mid
                else:
                    if F.from_float(float(m[1]))<self.pi:lo=mid
                    else:hi=mid
            ends.append(hi if upper else lo)
        assert 0<ends[0]<=ends[1]<1,'UNASSESSABLE_ENCLOSURE_GATE'
        return interval(*ends)
    def mass(self,label,w):
        key=label,w
        if key not in self.cache:
            if label.startswith('G_'):m=self.models[label[-1]].mass(w)
            elif label.startswith('C_'):
                z=label[-1];c=self.classes[z];n=bounds(c,('word',w));t=bounds(c,('W',));m=I.positive_mul(I.positive_add(self.models[z].mass(w),interval(F(n[0],t[1]),F(n[1],t[0]))),I.exact(F(1,2)))
            else:
                q=self.Qs[w] if w in self.Qs else self.mix(*(self.models[z].mass(w) for z in ('A','B')));m=I.positive_mul(q,self.gate(w,label))
            self.cache[key]=m
        return self.cache[key]
    def tail(self,words,budget):
        seen={words[0]};events=0;upper=0.;rows=[]
        for t,w in enumerate(words[1:],1):
            budget();h=int(w.startswith('q'));caps={}
            for label in self.den:
                mass=lex.sum_intervals([self.mass(label,s) for s in sorted(seen) if s.startswith('q')==bool(h)],self.audit);caps[label]=min(1.,float(I.divide(mass,self.den[label][h])[1])) if mass[1]>0 else 0.
            cap=max(caps.values());event=int(w in seen);events+=event
            if cap:upper=nextafter(upper+cap,inf)
            rows.append(dict(position=t,current_q_given=h,event=event,component_caps=caps));seen.add(w)
        return dict(opportunities=len(words)-1,observed_repeat_events=events,upper=upper,gap_bound_fraction=str(F(events)-F.from_float(upper)),targets=rows)

def minimum(options,audit):
    assert options and all(n>0 for pair in options for g,n in pair)
    def at(x):
        mask=[min(range(2),key=lambda j:pair[j][0]-x*pair[j][1]) for pair in options];g=sum(pair[j][0] for pair,j in zip(options,mask,strict=True));n=sum(pair[j][1] for pair,j in zip(options,mask,strict=True));return g/n,mask
    if not audit:
        x=sum(p[0][0] for p in options)/sum(p[0][1] for p in options)
        for _ in range(128):
            y,mask=at(x)
            if y==x:return y,mask
            assert y<x;x=y
        raise ArithmeticError('FRACTIONAL_MINIMUM_CAP')
    breaks=sorted({(a-b)/(n-m) for (a,n),(b,m) in options if n!=m});samples=([breaks[0]-1,*breaks,*[(a+b)/2 for a,b in zip(breaks,breaks[1:])],breaks[-1]+1] if breaks else [F()]);best=min(at(x)[0] for x in samples);_,mask=at(best);assert at(best)[0]==best;return best,mask
