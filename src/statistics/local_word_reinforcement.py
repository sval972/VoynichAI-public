"""Discriminate exchangeable word laws that agree exactly on all one- and two-draw events."""
from collections import Counter, defaultdict
from math import comb, log2
import numpy as np
from src.statistics.projected_word_generators import Generator, pooled, fit_mixture, records


def word_mass(gen,w,mix):
    _,p,f=gen.probability(w)
    return (1-mix)*p+mix*f


def third(gen,layout,mix,audit):
    slot,chain=gen.parameters_for(layout)
    prior={"^":1.}
    for step in chain:
        after=Counter()
        for a,v in prior.items():
            for b,p in step[a].items():after[b]+=v*p**3
        prior=after
    s3=sum(prior.values())
    if audit:
        back={c:1. for c in slot[-1]}
        for step in reversed(chain):
            back={a:sum(p**3*back[b] for b,p in q.items()) for a,q in step.items()}
        assert abs(s3-back["^"])<1e-12
    lex=gen.words[layout]
    if not lex:return s3
    mix3=(1-mix)**3*s3
    for w in lex:
        _,q,f=gen.probability(w)
        mix3+=3*(1-mix)**2*mix*q*q*f+3*(1-mix)*mix**2*q*f*f+mix**3*f**3
    return mix3


def moments(s2,s3,rho):
    a=(1-rho)/rho
    return (1-rho)*s2+rho, (a*a*s3+3*a*s2+2)/((a+1)*(a+2)), (1-rho)*s3+rho


def fit_rho(alphabet,groups,training,mix):
    order=sorted(training)
    observed=base=possible=0.
    for side in (0,1):
        gen=Generator(alphabet,pooled(groups,order[side::2]))
        for g in order[1-side::2]:
            templates=Counter()
            for w,n in groups[g].items():
                templates[gen.layout(w)]+=n
                observed+=comb(n,2)
            for t,n in templates.items():
                opportunities=comb(n,2)
                possible+=opportunities
                base+=opportunities*gen.moment(t,mix,False)[1][2]
    extra=possible-base
    return (min(max(observed-base,0.),extra)+1)/(extra+2)


def held(gen,words,mix,rho,audit):
    alpha=(1-rho)/rho
    buckets=defaultdict(dict)
    for w,n in words.items():buckets[gen.layout(w)][w]=n
    result=Counter()
    costs=np.zeros(3)
    for t,c in buckets.items():
        n=sum(c.values())
        probs={w:word_mass(gen,w,mix) for w in c}
        s2=gen.moment(t,mix,audit)[1][2]
        s3=third(gen,t,mix,audit)
        q2,d3,l3=moments(s2,s3,rho)
        result.update(words=n,actual_pairs=sum(comb(v,2) for v in c.values()),
                      actual_triples=sum(comb(v,3) for v in c.values()),
                      expected_pairs=comb(n,2)*q2,base_triples=comb(n,3)*s3,
                      diffuse_triples=comb(n,3)*d3,lock_triples=comb(n,3)*l3)
        independent=sum(v*log2(probs[w]) for w,v in c.items())
        diffuse=(sum(sum(log2(alpha*probs[w]+j) for j in range(v)) for w,v in c.items())
                 -sum(log2(alpha+j) for j in range(n)))
        lock=log2(1-rho)+independent
        if len(c)==1:
            lock=float(np.logaddexp2(lock,log2(rho)+log2(next(iter(probs.values())))))
        costs-=np.array([independent,diffuse,lock])
        if audit:
            history=Counter()
            logp=0.
            for w in sorted(c,reverse=True):
                for _ in range(c[w]):
                    logp+=log2((alpha*probs[w]+history[w])/(alpha+history.total()))
                    history[w]+=1
            assert abs(logp-diffuse)<1e-8
        for w,repeats in c.items():
            if len(c)-int(repeats==1)<2:continue
            # Any two different other words make template-wide locking impossible.
            posterior=(alpha*probs[w]+repeats-1)/(alpha+n-1)
            result["heterogeneous_sites"]+=repeats
            result["conditional_bits"]+=repeats*log2(posterior/probs[w])
            result["actual_returns"]+=repeats*(repeats>1)
            familiar=sum(probs.values())-(probs[w] if repeats==1 else 0.)
            result["expected_independent_returns"]+=repeats*familiar
            result["expected_diffuse_returns"]+=repeats*(alpha*familiar+n-1)/(alpha+n-1)
    return dict(**result,cost=costs.tolist())


def summarize(groups):
    rows=list(groups.values())
    quantities=("words","actual_pairs","actual_triples","expected_pairs","base_triples","diffuse_triples",
                "lock_triples","heterogeneous_sites","conditional_bits","actual_returns",
                "expected_independent_returns","expected_diffuse_returns")
    sums={k:sum(r.get(k,0) for r in rows) for k in quantities}
    usable=sum(r.get("heterogeneous_sites",0)>0 for r in rows)
    def measure(sub):
        c=np.mean([np.array(r["cost"])/r["words"] for r in sub],axis=0)
        chosen=[r for r in sub if r.get("heterogeneous_sites",0)]
        condition=np.mean([r["conditional_bits"]/r["heterogeneous_sites"] for r in chosen]) if chosen else 0.
        ratios=[sum(r[k] for r in sub)/max(1,sum(r[actual] for r in sub)) for k,actual in
                (("expected_pairs","actual_pairs"),("diffuse_triples","actual_triples"),("lock_triples","actual_triples"))]
        return [*c,c[2]-c[1],condition,*ratios]
    allsets=[rows,*[rows[:i]+rows[i+1:] for i in range(len(rows)) if len(rows)>1]]
    metrics=np.array([measure(rs) for rs in allsets])
    return dict(**sums,groups=len(rows),conditional_groups=usable,means=metrics[0].tolist(),
                minimum=metrics.min(axis=0).tolist(),maximum=metrics.max(axis=0).tolist())
