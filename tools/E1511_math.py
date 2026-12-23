"""Actual initial cue, exact feature marginal and finite conditional pairing."""
from collections import defaultdict
from itertools import product
from math import exp,fsum,log
import numpy as np
from tools import E1480 as profile
START,EOS=profile.prior.START,profile.prior.EOS
logsum=profile.prior.logsum
LAWS=('FULL','FEATURE','INDEPENDENT')


def feature(word):return len(word),word[0],word[-2:]


def feature_masses(b,queries,audit,budget=lambda:None):
    letters=b.alphabet;n=len(letters);index={c:i for i,c in enumerate(letters)};wanted=defaultdict(set)
    for f in queries:
        length,first,last=f;assert 1<=length<=64 and first in index and len(last)==min(2,length) and set(last)<=set(letters);wanted[first].add(f)
    firstrows=[b.row((START,c)) for c in letters];rows=[[b.row((a,c)) for c in letters] for a in letters]
    T=np.array([[[float(r[c]) for c in letters] for r in rs] for rs in rows]);stop=np.array([[float(r[EOS]) for r in rs] for rs in rows]);out={}
    for first,features in sorted(wanted.items()):
        i=index[first];maximum=max(f[0] for f in features);bylength=defaultdict(list)
        for f in features:bylength[f[0]].append(f)
        for f in bylength[1]:assert f[2]==first;out[f]=float(b.initial[first])*float(firstrows[i][EOS])
        alive=np.zeros((n,n));alive[i]=float(b.initial[first])*np.array([float(firstrows[i][c]) for c in letters])
        for length in range(2,maximum+1):
            budget()
            if length>2:
                if audit:alive=np.array([[fsum(float(alive[a,j])*float(T[a,j,k]) for a in range(n)) for k in range(n)] for j in range(n)])
                else:alive=np.einsum('ab,abc->bc',alive,T)
            for f in bylength[length]:a,c=map(index.get,f[2]);out[f]=float(alive[a,c]*stop[a,c])
    assert set(out)==set(queries) and all(x>0 and np.isfinite(x) for x in out.values())
    return out


def posteriors(logpriors,header_logs,feature_logs):
    full=[p+x for p,x in zip(logpriors,header_logs,strict=True)];coarse=[p+x for p,x in zip(logpriors,feature_logs,strict=True)]
    return dict(FULL=[x-logsum(full) for x in full],FEATURE=[x-logsum(coarse) for x in coarse],INDEPENDENT=list(logpriors))


def tail_log(posterior,tail):return logsum(p+x for p,x in zip(posterior,tail,strict=True))


def pairing(header_a,header_b,tail_a,tail_b,identical=False,audit=False):
    if identical:return dict(log_probabilities=[0.,0.,0.],contrasts=[0.,0.,0.],degenerate=True)
    ps=[]
    for law in LAWS:
        if audit:
            actual=logsum(p+x for p,x in zip(header_a[law],tail_a,strict=True))+logsum(p+x for p,x in zip(header_b[law],tail_b,strict=True))
            other=logsum(p+x for p,x in zip(header_b[law],tail_a,strict=True))+logsum(p+x for p,x in zip(header_a[law],tail_b,strict=True))
        else:
            actual=tail_log(header_a[law],tail_a)+tail_log(header_b[law],tail_b);other=tail_log(header_b[law],tail_a)+tail_log(header_a[law],tail_b)
        ps.append(actual-logsum([actual,other]))
    assert abs(ps[2]+log(2))<1e-10 and max(ps)<=1e-10
    f,c,i=ps
    return dict(log_probabilities=ps,contrasts=[(f-c)/log(2),(f-i)/log(2),(c-i)/log(2)],degenerate=False)


def selfcheck(audit):
    class Geometric:
        alphabet=('a','b')
        initial={'a':.6,'b':.4}
        def row(self,h):return {'a':.36,'b':.24,EOS:.4}
    b=Geometric();words=[''.join(x) for length in range(1,6) for x in product(b.alphabet,repeat=length)];qs=set(map(feature,words))
    masses=feature_masses(b,qs,audit);peer=feature_masses(b,qs,not audit)
    exact=defaultdict(float)
    for w in words:exact[feature(w)]+=b.initial[w[0]]*np.prod([b.row(())[c] for c in w[1:]])*.4
    assert max(abs(masses[f]-exact[f]) for f in qs)<1e-12 and max(abs(masses[f]-peer[f]) for f in qs)<1e-12
    class Rare(Geometric):initial={'a':1.-1e-25,'b':1e-25}
    f=(64,'b','bb');mass=feature_masses(Rare(),{f},audit)[f];target=1e-25*.6**61*.24**2*.4;assert abs(mass/target-1)<1e-12
    vocabulary=('aaba','abba','aaab','bbab');laws=[dict(zip(vocabulary,ps,strict=True)) for ps in ((.4,.1,.3,.2),(.1,.4,.2,.3))];priors=[.4,.6];post={};Q={w:fsum(p*d[w] for p,d in zip(priors,laws,strict=True)) for w in vocabulary}
    for w in vocabulary:
        M=[fsum(d[u] for u in vocabulary if feature(u)==feature(w)) for d in laws]
        post[w]=posteriors(list(map(log,priors)),[log(d[w]) for d in laws],list(map(log,M)))
    for name in LAWS:
        total=0.
        for h in vocabulary:
            tailmass=fsum(exp(tail_log(post[h][name],[log(d[a])+log(d[c]) for d in laws])) for a,c in product(vocabulary,repeat=2));assert abs(tailmass-1)<1e-12;total+=Q[h]*tailmass
        assert abs(total-1)<1e-12
    for h,k in product(vocabulary,repeat=2):
        ta=[2*log(d['aaba']) for d in laws];tb=[2*log(d['abba']) for d in laws];x=pairing(post[h],post[k],ta,tb,h==k,audit);y=pairing(post[k],post[h],ta,tb,h==k,not audit)
        if h!=k:assert max(abs(exp(a)+exp(c)-1) for a,c in zip(x['log_probabilities'],y['log_probabilities'],strict=True))<1e-12
        z=pairing(post[h],post[k],ta,ta,h==k,audit);assert max(map(abs,z['contrasts']))<1e-12
    assert pairing(post['aaba'],post['abba'],ta,tb,False,audit)['contrasts'][0]>0
    return dict(exhaustive_feature_mass=True,independent_feature_paths=True,rare_length64_mass=True,
                common_header_marginal_and_joint_normalization=True,swap_complementarity=True,identical_header_one_state=True,
                identical_tail_fair_odds=True,known_internal_cue_positive=True)
