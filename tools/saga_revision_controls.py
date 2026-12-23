"""Answer-free false-match checks requested by independent review."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
import math
import random

import numpy as np

from tools.saga_lexicon_gate import OUT, check_sources
from tools.saga_masked_audit import DONOR, TARGET, VISIBLE, parse, signatures


def interval(k,n):
    def cutoff(x,prob):
        low,high = 0.,1.
        for _ in range(55):
            mid = (low+high)/2
            cdf = sum(math.exp(math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)
                               +i*math.log(mid)+(n-i)*math.log1p(-mid)) for i in range(x+1))
            if cdf>prob:
                low = mid
            else:
                high = mid
        return (low+high)/2
    return [0. if k==0 else cutoff(k-1,0.975),1. if k==n else cutoff(k,0.025)]


def run():
    check_sources()
    d,t = parse(DONOR),parse(TARGET)
    coords,features = signatures(d,1)
    columns = np.ascontiguousarray(features.T)
    sizes = features.sum(axis=1)
    common = Counter(y for rs in d.values() for _,y in rs if y)
    top = set(sorted(common,key=lambda y:(-common[y],y))[:20])
    qualifies = np.array([all(d[p][i+k][1] for k in (9,16,23)) and
                          any(d[p][i+k][1] not in top for k in (9,16,23)) for p,i in coords])
    page_no = {p:i for i,p in enumerate(d)}
    pg = np.array([page_no[p] for p,i in coords])
    def count(cases,exclude):
        ids,patterns = signatures(cases,33)
        total = 0
        for (p,i),h in zip(ids,patterns):
            if h.sum()<5:
                continue
            hits = columns[h].sum(axis=0)
            union = sizes+h.sum()-hits
            score = hits/union
            if exclude:
                score[np.abs(pg-page_no[p])<=1] = -1
            first = int(score.argmax())
            if hits[first]<5 or score[first]<0.65 or not qualifies[first]:
                continue
            high = score[first]
            score[first] = -1
            total += int(high-score.max()>=0.15)
        return total,len(ids)
    # Keep the two corrupted self-copy offsets distinctive in each nonoverlapping window.
    mutated = {p:[((-1 if i%33==4 else -2) if i%33 in (4,26) else w,y)
                  for i,(w,y) in enumerate(rs)] for p,rs in d.items()}
    rng = random.Random(236302)
    shuffled = {}
    for p,rs in t.items():
        visible = [w for i,(w,_) in enumerate(rs) if i%33 in VISIBLE]
        rng.shuffle(visible)
        tape = iter(visible)
        shuffled[p] = [(next(tape) if i%33 in VISIBLE else 0,None) for i in range(len(rs))]
    results = {}
    for name,(calls,n) in [("donor_excluding_own_and_adjacent_pages",count(mutated,True)),
                           ("shuffled_target",count(shuffled,False)),("wrong_work",(1,333))]:
        bounds = interval(calls,n)
        results[name] = dict(calls=calls,windows=n,expected_per_1141=1141*calls/n,
                            binomial_95_per_1141=[1141*b for b in bounds])
    print(json.dumps(results,indent=1))
    (OUT/"false_calls.json").write_bytes((json.dumps(results,indent=1,sort_keys=True)+"\n").encode())


if __name__=="__main__":
    run()
