"""Prospective sign, pair, and whole-word probabilities conditional on a rendering layout."""
from collections import Counter, defaultdict
from math import comb
import numpy as np
from src.statistics.inverse_recording_units import fixed_codes
from src.statistics.rendered_sign_order import READINGS

MODELS=("slot","chain","lexical")


def records(books,folds,fold,audit):
    codes=fixed_codes(books,folds,fold,audit)
    alphabet={c:tuple(len(codes[v][c]) for v in READINGS[1:])
              for c in set.intersection(*(set(m) for m in codes.values()))
              if all(m[c] for m in codes.values())}
    groups=defaultdict(Counter)
    for key in sorted(set.intersection(*(set(books[v]) for v in READINGS))):
        rows=[books[v][key] for v in READINGS]
        if len(set(map(len,rows)))!=1:continue
        for w,z,t in zip(*rows):
            if len(w)>=2 and all(c in alphabet for c in w) and all(
                "".join(codes[v][c] for c in w)==s for v,s in zip(READINGS[1:],(z,t))):
                groups[key[0]][w]+=1
    return alphabet,groups


class Generator:
    def __init__(self, alphabet, counts):
        self.alphabet=alphabet
        self.allowed=defaultdict(list)
        for c,s in sorted(alphabet.items()):self.allowed[s].append(c)
        self.mass=Counter()
        self.slots=defaultdict(Counter)
        self.pairs=defaultdict(Counter)
        self.words=defaultdict(Counter)
        for w,n in counts.items():
            self.words[self.layout(w)][w]+=n
            for i,c in enumerate(w):
                self.mass[c]+=n
                self.slots[len(w),i][c]+=n
                if i:self.pairs[len(w),i,w[i-1]][c]+=n
        self.total=sum(self.mass.values())+len(alphabet)
        self.parameters={}
        self.word_probs={}
        self.moments={}

    def layout(self,w):
        return tuple(self.alphabet[c] for c in w)

    def parameters_for(self,layout):
        if layout in self.parameters:return self.parameters[layout]
        slot=[]
        chain=[]
        for i,s in enumerate(layout):
            current=self.allowed[s]
            prior=np.array([self.slots[len(layout),i][c]+8*(self.mass[c]+1)/self.total for c in current])
            prior=prior/prior.sum()
            slot.append(dict(zip(current,prior)))
            prev=self.allowed[layout[i-1]] if i else ["^"]
            condition={}
            for a in prev:
                masses=np.array([self.pairs[len(layout),i,a][c] for c in current])+8*prior
                condition[a]=dict(zip(current,masses/masses.sum()))
            chain.append(condition)
        self.parameters[layout]=slot,chain
        return slot,chain

    def probability(self,w):
        if w in self.word_probs:return self.word_probs[w]
        layout=self.layout(w)
        slot,chain=self.parameters_for(layout)
        p=q=1.
        for i,c in enumerate(w):
            p*=slot[i][c]
            q*=chain[i]["^" if not i else w[i-1]][c]
        empirical=self.words[layout]
        f=empirical[w]/empirical.total() if empirical else q
        self.word_probs[w]=float(p),float(q),float(f)
        return self.word_probs[w]

    def moment(self,layout,weight,audit):
        if (layout,weight) in self.moments:return self.moments[layout,weight]
        slot,chain=self.parameters_for(layout)
        slot_collision=np.prod([sum(p*p for p in col.values()) for col in slot])
        states={"^":1.}
        for col in chain:
            after=Counter()
            for a,prior in states.items():
                for c,p in col[a].items():after[c]+=prior*p*p
            states=after
        chain_collision=sum(states.values())
        lex=self.words[layout]
        observed=[self.probability(w) for w in lex]
        a,b,f=(np.array(observed).T if observed else (np.array([]),)*3)
        h=weight if lex else 0.
        known=np.array([a.sum(),b.sum(),(1-h)*b.sum()+h])
        collision=np.array([slot_collision,chain_collision,(1-h)**2*chain_collision+2*h*(1-h)*(b@f)+h*h*(f@f)])
        if audit:
            # The square of a normalized transition kernel is applied backwards here.
            back={c:1. for c in slot[-1]}
            for col in reversed(chain):
                back={a:sum(p*p*back[c] for c,p in nxt.items()) for a,nxt in col.items()}
            assert abs(back["^"]-chain_collision)<1e-12
            assert np.all(known>=0) and np.all(known<=1+1e-10) and np.all(collision<=1+1e-10)
        self.moments[layout,weight]=known,collision
        return known,collision


def pooled(groups,names):
    c=Counter()
    for g in names:c.update(groups[g])
    return c


def fit_mixture(alphabet,groups,training):
    # Cross-fit the lexical mixture among training groups only; the rendering code is fixed.
    ordered=sorted(training)
    rows=[]
    for side in (0,1):
        fit=ordered[side::2]
        test=ordered[1-side::2]
        gen=Generator(alphabet,pooled(groups,fit))
        for g in test:
            for w,n in groups[g].items():
                _,p,f=gen.probability(w)
                rows.append((p,f,n))
    if not rows:return .5
    p,f,n=np.array(rows).T
    lo,hi=0.,1.
    for _ in range(54):
        mid=(lo+hi)/2
        derivative=(n*(f-p)/((1-mid)*p+mid*f)).sum()+1/mid-1/(1-mid)
        if derivative>0:lo=mid
        else:hi=mid
    return (lo+hi)/2


def held_group(gen,words,weight,audit):
    cost=np.zeros(3)
    known=np.zeros(3)
    repeats=np.zeros(3)
    templates=Counter()
    actual=actual_pairs=possible=0
    fresh_cost=np.zeros(3)
    unseen=0
    for w,n in words.items():
        layout=gen.layout(w)
        p,q,f=gen.probability(w)
        probabilities=np.array([p,q,(1-weight)*q+weight*f])
        loss=-n*np.log2(probabilities)
        cost+=loss
        if w in gen.words[layout]:actual+=n
        else:
            fresh_cost+=loss
            unseen+=n
        templates[layout]+=n
        actual_pairs+=comb(n,2)
    for layout,n in templates.items():
        h,c=gen.moment(layout,weight,audit)
        known+=n*h
        repeats+=comb(n,2)*c
        possible+=comb(n,2)
    return dict(words=words.total(),unknown=unseen,actual_known=actual,actual_pairs=actual_pairs,
                opportunities=possible,cost=cost.tolist(),unknown_cost=fresh_cost.tolist(),
                expected_known=known.tolist(),expected_pairs=repeats.tolist())


def summarize(groups):
    rows=list(groups.values())
    n=sum(r["words"] for r in rows)
    unknown=sum(r["unknown"] for r in rows)
    actual=sum(r["actual_pairs"] for r in rows)
    means=np.array([np.array(r["cost"])/r["words"] for r in rows])
    omitted=[rows]+[[r for j,r in enumerate(rows) if j!=i] for i in range(len(rows))] if len(rows)>1 else [rows]
    gains=[]
    max_bias=[]
    pair_ratios=[]
    for sub in omitted:
        cost=np.mean([np.array(r["cost"])/r["words"] for r in sub],axis=0)
        gains.append([cost[0]-cost[1],cost[1]-cost[2]])
        max_bias.append(np.abs(np.mean([(np.array(r["expected_known"])-r["actual_known"])/r["words"] for r in sub],axis=0)))
        observed=sum(r["actual_pairs"] for r in sub)
        pair_ratios.append(np.sum([r["expected_pairs"] for r in sub],axis=0)/observed if observed else [0,0,0])
    gain=np.min(gains,axis=0)
    bias=np.max(max_bias,axis=0)
    low=np.min(pair_ratios,axis=0)
    high=np.max(pair_ratios,axis=0)
    calibrated=(bias<=.05)&(low>=.75)&(high<=1.25)
    return dict(groups=len(rows),words=n,unknown=unknown,observed_known=n-unknown,observed_pairs=actual,
                expected_known=np.sum([r["expected_known"] for r in rows],axis=0).tolist(),
                expected_pairs=np.sum([r["expected_pairs"] for r in rows],axis=0).tolist(),
                mean_cost=means.mean(axis=0).tolist(),least_gain=gain.tolist(),worst_known_bias=bias.tolist(),
                repeat_ratio_low=low.tolist(),repeat_ratio_high=high.tolist(),joint_calibration=calibrated.tolist(),
                score_pass=(gain>.10).tolist(),pooled_unknown_cost=(np.sum([r["unknown_cost"] for r in rows],axis=0)/unknown).tolist() if unknown else None)
