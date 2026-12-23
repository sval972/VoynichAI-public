"""Fixed half-empirical complete-word laws added to the frozen four profiles."""
from fractions import Fraction as F
from itertools import product
from math import inf,nextafter
from tools import E1547_core as old
I=old.I
LABELS=(*old.LABELS,'C_A','C_B')


def count50(probability,count,total):
    assert 0<probability<=1 and type(count)is int and type(total)is int and 0<=count<=total and total>0
    return (probability+F(count,total))/2


class Profiles:
    def __init__(self,models,prior,classes,stored_gate,audit,budget):
        self.four=old.Profiles(models,prior,classes,stored_gate,audit,budget);self.classes=classes;self.models=models;self.totals={z:c.total() for z,c in classes.items()};self.den=dict(self.four.den);self.cache={};records={}
        for label,z in (('C_A','A'),('C_B','B')):
            C=self.totals[z];assert C>0;nq=sum(n for w,n in classes[z].items() if w.startswith('q'));q=count50(models[z].initial['q'],nq,C);self.den[label]=[I.exact(1-q),I.exact(q)];records[z]=dict(fitting_total=C,fitting_q=nq,q_mass=I.pack(I.exact(q)),empirical_q_mass_exact=str(F(nq,C)))
        self.certificate=dict(original_four=self.four.certificate,count50=records,empirical_weight_exact='1/2',fullword_length_predicted=True,source_prior_for_old_Q=str(prior),new_marginal='At original prior: half oldQ + half empirical class-mixture; arbitrary policy marginals may change further')

    def mass(self,label,w):
        if label in old.LABELS:return self.four.mass(label,w)
        if w not in self.cache:
            a,b,*_=self.four.exact_masses(w);self.cache[w]=(I.exact(count50(a,self.classes['A'][w],self.totals['A'])),I.exact(count50(b,self.classes['B'][w],self.totals['B'])))
        return self.cache[w][0 if label=='C_A' else 1]


def tail(words,profiles,audit,budget):
    assert words;seen={words[0]};masses={z:[I.point(0.),I.point(0.)] for z in LABELS}
    for z in LABELS:masses[z][int(words[0].startswith('q'))]=profiles.mass(z,words[0])
    rows=[];observed=0;totals={name:0. for name in ('four','count50','six')}
    for t in range(1,len(words)):
        budget();h=int(words[t].startswith('q'));bounds={}
        for z in LABELS:
            mass=old.sum_intervals([profiles.mass(z,w) for w in sorted(seen) if int(w.startswith('q'))==h],True) if audit else masses[z][h]
            bounds[z]=min(1.,float(I.divide(mass,profiles.den[z][h])[1])) if mass[1]>0 else 0.
        caps=dict(four=max(bounds[z] for z in old.LABELS),count50=max(bounds[z] for z in ('C_A','C_B')));caps['six']=max(caps.values());event=int(words[t] in seen);observed+=event
        for name,value in caps.items():
            if value:totals[name]=nextafter(totals[name]+value,inf)
        rows.append(dict(position=t,current_q_given=h,seen_unique=len(seen),component_repeat_upper=bounds,repeat_upper=caps,event=event))
        if not event:
            seen.add(words[t])
            if not audit:
                for z in LABELS:masses[z][h]=I.positive_add(masses[z][h],profiles.mass(z,words[t]))
    return dict(targets=rows,opportunities=len(words)-1,observed_repeat_events=observed,upper_expected=totals)


def selfcheck():
    vocab=('aa','aaa','qa','qaaa');Bs=[dict(zip(vocab,[F(x,10) for x in raw],strict=True)) for raw in ([4,1,1,4],[1,4,4,1])];counts=[dict(zip(vocab,raw,strict=True)) for raw in ([8,0,2,0],[0,4,0,6])];pi=F(2,5);Q={w:pi*Bs[0][w]+(1-pi)*Bs[1][w] for w in vocab};g0=F(3,5);joint=[{w:Q[w]*old.gate(F(2*counts[0][w]+1,2*counts[1][w]+1),g0) for w in vocab}];joint.append({w:Q[w]-joint[0][w] for w in vocab});lex=[{w:J[w]/sum(J.values()) for w in vocab} for J in joint];empirical=[{w:F(c[w],sum(c.values())) for w in vocab} for c in counts];new=[{w:count50(B[w],c[w],sum(c.values())) for w in vocab} for B,c in zip(Bs,counts,strict=True)]
    checks=0
    for z,P in enumerate(new):
        assert sum(P.values())==1 and all(P[w]>0 for w in vocab)
        for h in (0,1):
            Bq=sum(Bs[z][w] for w in vocab if w.startswith('q')==bool(h));nq=sum(counts[z][w] for w in vocab if w.startswith('q')==bool(h));assert sum(P[w] for w in vocab if w.startswith('q')==bool(h))==count50(Bq,nq,sum(counts[z].values()))
        for L in (2,3,4):assert sum(P[w] for w in vocab if len(w)==L)==(sum(Bs[z][w] for w in vocab if len(w)==L)+sum(empirical[z][w] for w in vocab if len(w)==L))/2
        for w in vocab:
            lo,hi=I.exact(P[w]);assert F.from_float(float(lo))<=P[w]<=F.from_float(float(hi));checks+=1
            if not counts[z][w]:assert P[w]==Bs[z][w]/2>0
    assert all(pi*new[0][w]+(1-pi)*new[1][w]==(Q[w]+pi*empirical[0][w]+(1-pi)*empirical[1][w])/2 for w in vocab)
    assert any(pi*new[0][w]+(1-pi)*new[1][w]!=Q[w] for w in vocab)
    laws=Bs+lex+new;prefixes=0
    for n in range(1,4):
        for prefix in product(vocab,repeat=n):
            for h in (0,1):
                ps=[sum((P[w] for w in set(prefix) if w.startswith('q')==bool(h)),F())/sum(P[w] for w in vocab if w.startswith('q')==bool(h)) for P in laws];assert sum(ps,F())/6<=max(ps) and max(ps)>=max(ps[:4]) and max(ps)>=max(ps[4:]);prefixes+=1
    return dict(finite_prefix_mixtures=prefixes,exact_count_mass_enclosures=checks,proper_fullword_normalization=True,q_and_length_mass_predicted=True,positive_unknown_word_halfmass=True,changes_common_marginal=True,all_six_mixture_upper=True,weight_fixed_half_not_fitted=True)
