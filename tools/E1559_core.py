"""Finite exact-scaffold mass enclosures, independent forward/backward DPs."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from math import inf,nextafter
import numpy as np
from tools import E1549_core as six,E1539 as science
I=six.I
LABELS=six.LABELS


def flag(w):return len(w),w[0],w[-1]


def flag_masses(model,limit,audit,budget):
    initial,first,body,letters=science.kernel(model);ini,one,two=I.arrays(initial,first,body);n=len(letters)
    front=I.at(one,(slice(None),slice(0,n)));firststop=I.at(one,(slice(None),n));T=I.at(two,(slice(None),slice(None),slice(0,n)));stop=I.at(two,(slice(None),slice(None),n))
    out=I.point(np.zeros((limit+1,n,n)));short=I.positive_mul(ini,firststop)
    for j in range(n):out[0][1,j,j],out[1][1,j,j]=I.at(short,j)
    if audit:
        lastmask=np.eye(n)[:,None,:];back=(stop[0][None,:,:]*lastmask,stop[1][None,:,:]*lastmask)
        for length in range(2,limit+1):
            budget();p=I.positive_mul((front[0][None,:,:],front[1][None,:,:]),back);mass=I.positive_sum(p,2,True);mass=I.positive_mul((mass[0].T,mass[1].T),(ini[0][:,None],ini[1][:,None]));out[0][length],out[1][length]=mass
            if length<limit:
                value=I.point(np.zeros((n,n,n)))
                for c in range(n):
                    term=I.positive_mul(I.at(T,(slice(None),slice(None),c)),(back[0][:,:,c][:,None,:],back[1][:,:,c][:,None,:]));value=I.positive_add(value,term)
                back=value
    else:
        start=I.positive_mul((ini[0][:,None],ini[1][:,None]),front);mask=np.eye(n)[:,:,None];alive=(start[0][:,None,:]*mask,start[1][:,None,:]*mask)
        for length in range(2,limit+1):
            budget();mass=I.positive_sum(I.positive_mul(alive,(stop[0][None,:,:],stop[1][None,:,:])),1,False);out[0][length],out[1][length]=mass
            if length<limit:
                terms=I.positive_mul((alive[0][:,:,:,None],alive[1][:,:,:,None]),(T[0][None,:,:,:],T[1][None,:,:,:]));alive=I.positive_sum(terms,1,False)
    return out


class Scaffold:
    def __init__(self,profiles,limit,audit,budget):
        self.profiles,self.audit=profiles,audit;self.letters=profiles.models['A'].alphabet;self.index={c:i for i,c in enumerate(self.letters)};self.limit=limit
        self.G={z:flag_masses(m,limit,audit,budget) for z,m in profiles.models.items()};four=profiles.four;records=defaultdict(list);counts={z:Counter() for z in ('A','B')}
        for z,c in profiles.classes.items():
            for w,n in c.items():counts[z][flag(w)]+=n
        for w in sorted(set().union(*(set(c) for c in profiles.classes.values()))):
            if len(w)<=limit:
                budget();a,b,ja,jb=four.exact_masses(w);records[flag(w)].append((four.prior*a+(1-four.prior)*b,ja,jb))
        self.records,self.counts=records,counts;self.cache={};self.details={};self.certificate=dict(limit=limit,letters=list(self.letters),G={z:I.pack(a) for z,a in self.G.items()},finite_vocabulary_records=sum(map(len,records.values())),method='backward last-sign bridge' if audit else 'forward first-sign states')

    def denominators(self,key):
        if key not in self.cache:
            L,f,l=key;ix=L,self.index[f],self.index[l];A,B=(I.at(self.G[z],ix) for z in ('A','B'));q=I.positive_add(I.positive_mul(I.exact(self.profiles.four.prior),A),I.positive_mul(I.exact(1-self.profiles.four.prior),B));rows=self.records.get(key,[])
            known=six.old.sum_intervals([I.exact(r[0]) for r in rows],self.audit);raw=I.sub(q,known);remaining=(np.maximum(0.,raw[0]),np.minimum(q[1],raw[1]));assert remaining[0]<=remaining[1]
            LA,LB=[I.positive_add(six.old.sum_intervals([I.exact(r[k]) for r in rows],self.audit),I.positive_mul(remaining,I.exact(g))) for k,g in ((1,self.profiles.four.g0),(2,1-self.profiles.four.g0))]
            CA,CB=[I.positive_mul(I.exact(F(1,2)),I.positive_add(G,I.exact(F(self.counts[z][key],self.profiles.totals[z])))) for z,G in (('A',A),('B',B))]
            masses=dict(zip(LABELS,(A,B,LA,LB,CA,CB),strict=True));assert all(m[0]>0 for m in masses.values());self.cache[key]=masses
            self.details[key]=dict(scaffold=list(key),Q_mass=I.pack(q),known_Q_mass=I.pack(known),raw_remaining=I.pack(raw),remaining=I.pack(remaining),normalizers={z:I.pack(m) for z,m in masses.items()})
        return self.cache[key]


def tail(words,scaffold,audit,budget):
    seen={words[0]};byflag=defaultdict(set);byflag[flag(words[0])].add(words[0]);masses={};rows=[];total=0.;events=0
    for t in range(1,len(words)):
        budget();key=flag(words[t]);earlier=byflag[key];den=scaffold.denominators(key)
        if audit or key not in masses:
            masses[key]={z:six.old.sum_intervals([scaffold.profiles.mass(z,w) for w in sorted(earlier)],audit) for z in LABELS}
        bounds={z:min(1.,float(I.divide(masses[key][z],den[z])[1])) if earlier else 0. for z in LABELS};upper=max(bounds.values());event=int(words[t] in seen);events+=event
        if upper:total=nextafter(total+upper,inf)
        rows.append(dict(position=t,scaffold_given=list(key),compatible_earlier_unique=len(earlier),component_upper=bounds,repeat_upper=upper,event=event))
        if not event:
            seen.add(words[t]);earlier.add(words[t])
            if not audit:
                for z in LABELS:masses[key][z]=I.positive_add(masses[key][z],scaffold.profiles.mass(z,words[t]))
    return dict(targets=rows,opportunities=len(words)-1,observed_repeat_events=events,upper_expected=total,fully_given_targets=sum(len(w)<=2 for w in words[1:]))


def tiny():
    class Toy:
        alphabet=['a','q','y'];initial=dict(a=F(1,2),q=F(1,3),y=F(1,6))
        def __init__(self,offset):
            self.offset=offset
            if offset:self.initial=dict(a=F(1,6),q=F(1,2),y=F(1,3))
        def row(self,context):
            vals=[1+(sum(map(ord,context[-1]))+j+self.offset)%4 for j in range(4)];d=sum(vals);return dict(zip((*self.alphabet,science.old.prior.EOS),(F(x,d) for x in vals),strict=True))
    models={z:Toy(i) for i,z in enumerate(('A','B'))};classes=dict(A=Counter({'aa':3,'qay':2}),B=Counter({'ay':2,'qq':4}));p=F(2,5);profiles=[six.Profiles(models,p,classes,.5,a,lambda:None) for a in (False,True)];ss=[Scaffold(x,5,a,lambda:None) for x,a in zip(profiles,(False,True),strict=True)];checks=0
    for L in range(1,6):
        exact=defaultdict(lambda:[F() for _ in LABELS])
        for cs in product(models['A'].alphabet,repeat=L):
            w=''.join(cs);a,b,ja,jb=profiles[0].four.exact_masses(w);values=(a,b,ja,jb,six.count50(a,classes['A'][w],sum(classes['A'].values())),six.count50(b,classes['B'][w],sum(classes['B'].values())))
            for k,v in enumerate(values):exact[flag(w)][k]+=v
        for key,values in exact.items():
            for s in ss:
                den=s.denominators(key)
                for z,truth in zip(LABELS,values,strict=True):
                    lo,hi=den[z];assert F.from_float(float(lo))<=truth<=F.from_float(float(hi)),(key,z,truth,lo,hi);checks+=1
    for words in (['a','a','q','q'],['aa','aa','qa','aa'],['aaa','aya','aaa','aya'],['qay','qqy','qay','qqy']):
        a,b=[tail(words,s,q,lambda:None) for s,q in zip(ss,(False,True),strict=True)];science.compare(a,b)
        assert a['observed_repeat_events']==len(words)-len(set(words))
        for row in a['targets']:
            if row['scaffold_given'][0]<=2:assert row['repeat_upper']==row['event']
    return dict(exact_scaffold_mass_enclosures=checks,all_strings_through_length5=True,six_finite_conditional_laws=True,independent_forward_backward=True,first_EOS_and_endpoints=True,unique_seen_donors=True,fully_given_shortwords=True)
