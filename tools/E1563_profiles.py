"""Existing off-fold profiles with q/length conditional normalizers."""
from collections import Counter
from fractions import Fraction as F
from math import log
import numpy as np
from tools import E1559_core as flagcore,E1549 as fixed,E1563_core as core
I=flagcore.I
LABELS=('A','B')


class LexQ:
    def __init__(self,profiles,z,h,lengths):
        self.profiles,self.label,self.h,self.lengths=profiles,'L_'+z,h,lengths;self.den=profiles.four.den[self.label][h];self.logs={}
    def logp(self,w):
        assert int(w.startswith('q'))==self.h
        if w not in self.logs:self.logs[w]=log(core.midpoint(self.profiles.mass(self.label,w)))-log(core.midpoint(self.den))
        return self.logs[w]
    def pL(self,L):return self.lengths[L]


def build(counts,classes,prior,cert,limit,audit,budget):
    models={z:fixed.science.old.ProfileLaw(counts,classes[z],sorted(fixed.base.ALPHABET),audit) for z in LABELS};profiles=fixed.core.Profiles(models,prior,classes,cert['unseen_gate'],audit,budget);scaffold=flagcore.Scaffold(profiles,limit,audit,budget);letters=scaffold.letters
    known={h:{L:[] for L in range(1,limit+1)} for h in (0,1)}
    for w in sorted(set(classes['A'])|set(classes['B'])):
        if len(w)<=limit:
            a,b,ja,jb=profiles.four.exact_masses(w);known[int(w.startswith('q'))][len(w)].append((prior*a+(1-prior)*b,ja,jb))
    qmass={z:{h:sum((p for c,p in models[z].initial.items() if (c=='q')==bool(h)),F()) for h in (0,1)} for z in LABELS};Glen={z:{h:{} for h in (0,1)} for z in LABELS};Ginterval={z:{h:{} for h in (0,1)} for z in LABELS};Llen={z:{h:{} for h in (0,1)} for z in LABELS};Linterval={z:{h:{} for h in (0,1)} for z in LABELS};raw_remainders=[]
    for h in (0,1):
        ids=[i for i,c in enumerate(letters) if int(c=='q')==h]
        for L in range(1,limit+1):
            budget();G={z:I.total(I.at(scaffold.G[z],(L,ids,slice(None))),audit) for z in LABELS}
            for z in LABELS:
                a=I.divide(G[z],I.exact(qmass[z][h]));Ginterval[z][h][str(L)]=I.pack(a);Glen[z][h][L]=core.midpoint(a)
            Q=I.positive_add(I.positive_mul(I.exact(prior),G['A']),I.positive_mul(I.exact(1-prior),G['B']));rows=known[h][L];given=flagcore.six.old.sum_intervals([I.exact(r[0]) for r in rows],audit);raw=I.sub(Q,given);remaining=(np.maximum(0.,raw[0]),np.minimum(Q[1],raw[1]));assert remaining[0]<=remaining[1]
            for z,k,g in (('A',1,profiles.four.g0),('B',2,1-profiles.four.g0)):
                mass=I.positive_add(flagcore.six.old.sum_intervals([I.exact(r[k]) for r in rows],audit),I.positive_mul(remaining,I.exact(g)));p=I.divide(mass,profiles.four.den['L_'+z][h]);Linterval[z][h][str(L)]=I.pack(p);Llen[z][h][L]=core.midpoint(p)
            raw_remainders.append(dict(q=h,L=L,Q=I.pack(Q),known=I.pack(given),raw_remaining=I.pack(raw),remaining=I.pack(remaining)))
    kernels={z:{h:core.QKernel(models[z],h,audit,Glen[z][h]) for h in (0,1)} for z in LABELS};lex={z:{h:LexQ(profiles,z,h,Llen[z][h]) for h in (0,1)} for z in LABELS};Lq={z:{h:core.midpoint(profiles.four.den['L_'+z][h]) for h in (0,1)} for z in LABELS};LM={z:core.midpoint(I.positive_add(*profiles.four.den['L_'+z])) for z in LABELS}
    certificate=dict(prior_exact=str(prior),qmass_exact={z:{str(h):str(p) for h,p in hs.items()} for z,hs in qmass.items()},six_profile_certificate=profiles.certificate,G_length_intervals=Ginterval,LEX_length_intervals=Linterval,LEX_class_mass=LM,LEX_q_raw_mass=Lq,lexical_remainder_witnesses=raw_remainders,limit=limit,no_length_truncation=True)
    return dict(kernels=kernels,lex=lex,prior=prior,qmass=qmass,LEX_M=LM,LEX_q=Lq,certificate=certificate)


def line(words,parameters,audit):
    n=Counter(int(w.startswith('q')) for w in words);p=parameters['prior'];exactq=[pi*__import__('math').prod(parameters['qmass'][z][h]**n[h] for h in (0,1)) for z,pi in (('A',p),('B',1-p))];total=sum(exactq,F());exactq=[x/total for x in exactq];Gweights=[log(float(x)) for x in exactq];Lweights=[log(parameters['LEX_M'][z])+sum(n[h]*log(parameters['LEX_q'][z][h]/parameters['LEX_M'][z]) for h in (0,1)) for z in LABELS];components=[];matching_error=0.
    for z in LABELS:
        ks=parameters['kernels'][z];a=core.star_prefixes(words,ks,audit);b=core.chain_prefixes(words,ks);d=dict(STAR=a,CHAIN=b,IID=core.iid_prefixes(words,ks),LEX=core.iid_prefixes(words,parameters['lex'][z]));counts=Counter()
        for j,w in enumerate(words,1):
            counts[int(w.startswith('q'))]+=1
            if max(counts.values())<=2:matching_error=max(matching_error,abs(a['q'][j]-b['q'][j]))
        components.append(d)
    assert matching_error<1e-7
    result={}
    for model in ('STAR','CHAIN','IID','LEX'):
        weights=Lweights if model=='LEX' else Gweights
        result[model]={mode:core.mixture_prefixes([d[model][mode] for d in components],[weights[i]+(d[model]['length_joint'] if mode=='L' else 0.) for i,d in enumerate(components)],audit) for mode in ('q','L')}
    return result,dict(max_pair_matched_prefix_log_error=matching_error,max_anchor_states=max(d['STAR']['max_anchor_states'] for d in components),class_q_posterior_exact=list(map(str,exactq)))
