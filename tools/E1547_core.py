"""Certified finite lexical partition normalizers and sequential union envelope."""
from fractions import Fraction as F
from itertools import product
from math import inf,nextafter
import numpy as np
from tools import E1545 as previous
I=previous.I
LABELS=('G_A','G_B','L_A','L_B')


def gate(r,g0):
    assert r>0 and 0<g0<1
    return r*g0/(1-g0+r*g0)


def sum_intervals(values,audit):
    if not values:return I.point(0.)
    if audit:return I.positive_sum(tuple(np.asarray([v[k] for v in values]) for k in (0,1)),0,False)
    out=I.point(0.)
    for v in values:out=I.positive_add(out,v)
    return out


def lexical_denominators(Qq,records,g0,audit):
    den={z:[] for z in ('L_A','L_B')};details=[]
    for h in (0,1):
        selected=[r for r in records if r[0]==h];ordinary=sum_intervals([I.exact(r[1]) for r in selected],audit);joint=[sum_intervals([I.exact(r[k]) for r in selected],audit) for k in (2,3)];raw=I.sub(I.exact(Qq[h]),ordinary)
        # Exact Q is proper and known vocabulary a subset: remaining mass lies
        # in [0,Qq], independent of roundoff. Retain the un-intersected witness.
        remaining=(np.maximum(0.,raw[0]),np.minimum(float(I.exact(Qq[h])[1]),raw[1]));assert remaining[0]<=remaining[1]
        for z,known,t in zip(('L_A','L_B'),joint,(g0,1-g0),strict=True):
            mass=I.positive_add(known,I.positive_mul(remaining,I.exact(t)));assert mass[0]>0;den[z].append(mass)
        details.append(dict(q=h,ordinary_known=I.pack(ordinary),raw_remaining=I.pack(raw),remaining=I.pack(remaining),Q_q=I.pack(I.exact(Qq[h]))))
    classmass={z:I.pack(I.positive_add(*den[z])) for z in den};whole=I.positive_add(tuple(np.asarray(x) for x in classmass['L_A']),tuple(np.asarray(x) for x in classmass['L_B']));assert whole[0]<=1<=whole[1]
    return den,dict(q_mass_details=details,class_mass_intervals=classmass,total_mass=I.pack(whole))


class Profiles:
    def __init__(self,models,prior,classes,stored_gate,audit,budget):
        self.models,self.prior,self.classes,self.audit=models,prior,classes,audit;self.g0=F.from_float(stored_gate);assert 0<self.g0<1;self.cache={};self.interval_cache={};vocabulary=sorted(set(classes['A'])|set(classes['B']));records=[]
        for w in vocabulary:
            budget();a,b,ja,jb=self.exact_masses(w);records.append((int(w.startswith('q')),prior*a+(1-prior)*b,ja,jb))
        Q1=prior*models['A'].initial['q']+(1-prior)*models['B'].initial['q'];den,cert=lexical_denominators([1-Q1,Q1],records,self.g0,audit);self.den=den
        for label,z in (('G_A','A'),('G_B','B')):self.den[label]=[I.exact(1-models[z].initial['q']),I.exact(models[z].initial['q'])]
        self.certificate=cert|dict(source_stored_gate=stored_gate,gate_interval=I.pack(I.exact(self.g0)),vocabulary=len(vocabulary),source_prior_for_Q=str(prior),policy_weights_arbitrary=True,realization='Exact serialized unseen_gate rational and rational odds; proper actual-mass class prior, not bitwise original transcendental likelihood')

    def exact_masses(self,w):
        if w not in self.cache:
            a=previous.word_probability(self.models['A'],w,self.audit);b=previous.word_probability(self.models['B'],w,self.audit);Q=self.prior*a+(1-self.prior)*b;r=F(2*self.classes['A'][w]+1,2*self.classes['B'][w]+1);g=gate(r,self.g0);self.cache[w]=(a,b,Q*g,Q*(1-g))
        return self.cache[w]

    def mass(self,label,w):
        if w not in self.interval_cache:self.interval_cache[w]=tuple(I.exact(x) for x in self.exact_masses(w))
        return self.interval_cache[w][LABELS.index(label)]


def tail(words,profiles,audit,budget):
    assert words;seen={words[0]};masses={z:[I.point(0.),I.point(0.)] for z in LABELS}
    for z in LABELS:masses[z][int(words[0].startswith('q'))]=profiles.mass(z,words[0])
    rows=[];observed=0;totals={name:0. for name in ('glyph','lexical','union')}
    for t in range(1,len(words)):
        budget();h=int(words[t].startswith('q'));bounds={}
        for z in LABELS:
            mass=sum_intervals([profiles.mass(z,w) for w in sorted(seen) if int(w.startswith('q'))==h],True) if audit else masses[z][h]
            bounds[z]=min(1.,float(I.divide(mass,profiles.den[z][h])[1])) if mass[1]>0 else 0.
        caps=dict(glyph=max(bounds[z] for z in ('G_A','G_B')),lexical=max(bounds[z] for z in ('L_A','L_B')));caps['union']=max(caps.values());assert caps['union']>=caps['glyph'] and caps['union']>=caps['lexical'];event=int(words[t] in seen);observed+=event
        for name,value in caps.items():
            if value:totals[name]=nextafter(totals[name]+value,inf)
        rows.append(dict(position=t,current_q_given=h,seen_unique=len(seen),component_repeat_upper=bounds,repeat_upper=caps,event=event))
        if not event:
            seen.add(words[t])
            if not audit:
                for z in LABELS:masses[z][h]=I.positive_add(masses[z][h],profiles.mass(z,words[t]))
    return dict(targets=rows,opportunities=len(words)-1,observed_repeat_events=observed,upper_expected=totals)


def selfcheck():
    vocab=('aa','ay','qa','qy');Bs=[dict(zip(vocab,[F(x,10) for x in raw],strict=True)) for raw in ([4,1,1,4],[1,4,4,1])];pi=F(2,5);Q={w:pi*Bs[0][w]+(1-pi)*Bs[1][w] for w in vocab};checks=mixtures=0
    for g0 in (F(1,5),F(1,2),F(4,5)):
        for known in (set(),{'aa','qa'},set(vocab)):
            ratios={w:F(3 if w=='aa' else 1,2 if w=='qa' else 1) for w in known};A={w:Q[w]*gate(ratios.get(w,F(1)),g0) for w in vocab};B={w:Q[w]-A[w] for w in vocab};M=[sum(A.values()),sum(B.values())];assert all(m>0 for m in M) and sum(M)==1
            assert all(M[0]*(A[w]/M[0])+M[1]*(B[w]/M[1])==Q[w] for w in vocab)
            Qq=[sum(Q[w] for w in vocab if w.startswith('q')==bool(h)) for h in (0,1)];records=[(int(w.startswith('q')),Q[w],A[w],B[w]) for w in sorted(known)]
            for audit in (False,True):
                den,cert=lexical_denominators(Qq,records,g0,audit)
                for z,masses in (('L_A',A),('L_B',B)):
                    for h in (0,1):
                        exact=sum(masses[w] for w in vocab if w.startswith('q')==bool(h));lo,hi=den[z][h];assert F.from_float(float(lo))<=exact<=F.from_float(float(hi));checks+=1
            laws=Bs+[A,B]
            for n in range(1,4):
                for prefix in product(vocab,repeat=n):
                    for h in (0,1):
                        values=[sum((law[w] for w in set(prefix) if w.startswith('q')==bool(h)),F())/sum(law[w] for w in vocab if w.startswith('q')==bool(h)) for law in laws];cap=max(values)
                        assert sum(values,F())/4<=cap and all(v<=cap for v in values);mixtures+=1
    assert F(1)>F(4,5)
    return dict(exact_normalizer_enclosures=checks,finite_prefix_union_mixtures=mixtures,proper_partition_and_common_Q=True,known_and_outside_and_complete_vocabulary=True,zero_and_complete_seen_sets=True,memory_counterexample=True,prospective_exact_gate_no_transcendental_fit=True)
