"""A bounded, identity-blind detector; it accepts only lists of within-line signs."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import math
import random
import statistics
import sys

import numpy as np


def clusters(lines, alphabet, counts):
    # First-observation order makes the complete search invariant to a bijection
    # on opaque sign IDs, including ties in this exploratory linkage.
    d=len(alphabet)
    idx={s:i for i,s in enumerate(alphabet)}
    profiles=np.zeros((d,2*d),dtype=float)
    for row in lines:
        for a,b in zip(row,row[1:]):
            profiles[idx[a],d+idx[b]]+=1
            profiles[idx[b],idx[a]]+=1
    profiles/=np.maximum(np.linalg.norm(profiles,axis=1,keepdims=True),1)
    similarity=profiles@profiles.T
    active=[(i,) for i,s in enumerate(alphabet) if counts[s]>=3]
    while len(active)>1:
        best=max((float(np.mean(similarity[np.ix_(a,b)])),-i,-j)
                 for i,a in enumerate(active) for j,b in enumerate(active) if i<j)
        i,j=-best[1],-best[2]
        merged=tuple(sorted(active[i]+active[j]))
        active.pop(j);active.pop(i);active.append(merged);active.sort()
        if 2<=len(merged)<=32:
            internal=[similarity[x,y] for k,x in enumerate(merged) for y in merged[:k]]
            yield tuple(alphabet[i] for i in merged),float(np.mean(internal))


def evidence(lines, selected):
    forms=[[],[]]
    for i,row in enumerate(lines):
        positions=[j for j,s in enumerate(row) if s in selected]
        for a,b in zip(positions,positions[1:]):
            forms[i%2].append(tuple(row[a+1:b]))
    gaps=forms[0]+forms[1]
    if len(gaps)<40 or min(map(len,forms))==0:return None
    lengths=[len(g) for g in gaps]
    if not 2<=statistics.median(lengths)<=10 or lengths.count(0)>.08*len(gaps):return None
    dictionaries=[set(g for g in part if 2<=len(g)<=16) for part in forms]
    recovered=sum(g in dictionaries[1-i] for i,part in enumerate(forms) for g in part)
    return Fraction(recovered,len(gaps)),len(dictionaries[0]&dictionaries[1]),len(gaps)


def subset(pool,costs,k,target):
    # Exact subset-count and mass feasibility: retain a bitset per cardinality.
    stages=[[1]+[0]*k]
    mask=(1<<(target+1))-1
    for s in pool:
        prev=stages[-1]
        stages.append([1]+[prev[i]|((prev[i-1]<<costs[s])&mask) for i in range(1,k+1)])
    if not ((stages[-1][k]>>target)&1):return None
    result=[]
    for n in range(len(pool),0,-1):
        if (stages[n-1][k]>>target)&1:continue
        s=pool[n-1];result.append(s);target-=costs[s];k-=1
    assert k==target==0
    return result


def calls(payload):
    if set(payload)!={"lines"} or not all(isinstance(row,list) and all(type(s) is int and s>=0 for s in row)
                                          for row in payload["lines"]):
        raise ValueError("anonymous lines only")
    lines=payload["lines"];counts=Counter(s for row in lines for s in row)
    alphabet=list(counts); candidates=[]
    for c,cosine in clusters(lines,alphabet,counts):
        mass=sum(counts[s] for s in c)
        if not .05*counts.total()<=mass<=.4*counts.total():continue
        e=evidence(lines,set(c))
        if e is None:continue
        recurrence,types,gaps=e
        candidates.append((c,recurrence,types,round(cosine,9),gaps))
    def winner(rows,score):
        if not rows:return []
        top=max(map(score,rows));ties=[r for r in rows if score(r)==top]
        return list(ties[0][0]) if len(ties)==1 else []
    chosen=winner([r for r in candidates if r[1]>=Fraction(1,4) and r[2]>=4],lambda r:(r[1],r[3]))
    local=winner(candidates,lambda r:r[3])
    k=len(chosen);mass=sum(counts[s] for s in chosen)
    frequent=sorted(alphabet,key=lambda s:-counts[s])[:k]
    # Do not release an arbitrary cut through a block of tied type frequencies.
    if k and k<len(alphabet) and counts[frequent[-1]]==sorted(counts.values(),reverse=True)[k]:
        frequent=[]
    contrast=subset([s for s in alphabet if s not in chosen],counts,k,mass) if k else None
    if k and contrast is None:
        for s in chosen:
            contrast=subset([x for x in alphabet if x!=s],counts,k,mass)
            if contrast is not None:break
    if contrast is not None:
        assert len(contrast)==k and sum(counts[s] for s in contrast)==mass and set(contrast)!=set(chosen)
    return dict(calls={"recurrence":chosen,"local":local,"frequency":frequent,"equal_type_and_mass":contrast},
                candidates=len(candidates),types=len(counts),signs=counts.total(),rows=len(lines))


def challenge(seed):
    r=random.Random(seed)
    vocabulary=[tuple(r.randrange(17) for _ in range(r.randint(3,8))) for _ in range(120)]
    # Plaintext corpus of repeating words, independently homophonically enciphered delimiters.
    positive=[]; omitted=[]; retained=[]
    for _ in range(240):
        line=[]
        for _ in range(8):
            word=r.choice(vocabulary)
            line.extend(word);line.append(100+r.randrange(12))
        positive.append(line[:-1])
        # Same length, with genuine gaps suppressed and a recurring ordinary vowel
        # in specific lexical environments; plentiful non-boundary lexical classes.
        other=[]
        while len(other)<len(line)-1:
            word=list(r.choice(vocabulary))
            if len(word)>3:word[1]=100+r.randrange(12)
            other.extend(word)
        omitted.append(other[:len(line)-1])
    def opaque(rows):
        inventory=sorted({s for row in rows for s in row});ids=r.sample(range(1,10**9),len(inventory))
        key=dict(zip(inventory,ids))
        return {"lines":[[key[s] for s in row] for row in rows]}, {key.get(s) for s in range(100,112)}-{None}
    for rows,kind in [(positive,"positive"),(positive,"lexical_prefix_twin"),(omitted,"omitted_vowel")]:
        # In the exact twin these same latent positions carry the word-initial
        # vowel of each noninitial word. True boundaries themselves emit nothing.
        payload,known=opaque(rows);prediction=calls(payload)
        truth=known if kind=="positive" else set()
        cnt=Counter(s for row in payload["lines"] for s in row)
        for name,proposed in prediction["calls"].items():
            if proposed is None:
                retained.append(dict(seed=seed,kind=kind,method=name,unavailable=True));continue
            p=set(proposed)
            retained.append(dict(seed=seed,kind=kind,method=name,selected=len(p),correct=len(p&truth),
                false=len(p-truth),truth=len(truth),true_mass=sum(cnt[x] for x in truth),
                correct_mass=sum(cnt[x] for x in p&truth),false_mass=sum(cnt[x] for x in p-truth),
                lexical_class_selected=len(p&known),n=cnt.total()))
    return retained


if __name__=="__main__":
    if sys.argv[1]=="synthetic":
        result=[row for seed in range(71221,71229) for row in challenge(seed)]
    else:
        raw=Path(sys.argv[1]).read_bytes();result={"input_sha256":sha256(raw).hexdigest(),**calls(json.loads(raw))}
    with Path(sys.argv[2]).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
