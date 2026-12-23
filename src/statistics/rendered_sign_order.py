"""Preserve unit-internal spelling, sign slots and full widths; test cross-unit order."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import pairwise
from math import log2
import numpy as np
from src.statistics.inverse_recording_units import fixed_codes
from src.statistics.unanchored_reading_code import VIEWS

READINGS=("FG_FSG",*VIEWS)
DRAWS=511


class EdgeScore:
    def __init__(self, words):
        self.edges=Counter()
        for w in words:
            self.edges.update(pairwise(w))
        self.before=Counter()
        self.after=Counter()
        for (a,b),n in self.edges.items():
            self.before[a]+=n
            self.after[b]+=n
        self.mass=sum(self.after.values())+len(self.after)+1

    @lru_cache(maxsize=4096)
    def weight(self,a,b):
        prior=(self.after[b]+1)/self.mass
        return log2((self.edges[a,b]+8*prior)/((self.before[a]+8)*prior))


def observations(books,folds,fold,audit):
    maps=fixed_codes(books,folds,fold,audit)
    seen={v:{w for k,words in books[v].items() if folds[k[0]]!=fold for w in words} for v in READINGS}
    laws={v:EdgeScore(w for k,words in books[v].items() if folds[k[0]]!=fold for w in words) for v in READINGS}
    data=defaultdict(list)
    counts=Counter()
    for key,words in sorted(books["FG_FSG"].items()):
        if folds[key[0]]!=fold or not all(key in books[v] and len(books[v][key])==len(words) for v in VIEWS):
            continue
        for j,w in enumerate(words):
            counts["common_ranks"]+=1
            if not all(maps[v].get(c) for c in w for v in VIEWS):
                continue
            cells=tuple((c,maps[VIEWS[0]][c],maps[VIEWS[1]][c]) for c in w)
            forms=tuple("".join(x) for x in zip(*cells))
            if forms!=tuple(books[v][key][j] for v in READINGS):
                continue
            counts["exact_nonempty"]+=1
            if len(cells)<2:continue
            data[key[0],"ALL"].append(cells)
            if all(word not in seen[v] for v,word in zip(READINGS,forms)):
                data[key[0],"NOVEL"].append(cells)
    return laws,data,counts


def group(words,laws,seed,audit,draws=DRAWS):
    strata=defaultdict(list)
    for w in words:
        strata[tuple(tuple(map(len,c)) for c in w)].append(w)
    rng=np.random.default_rng(seed)
    out={}
    # One coherent word permutation per slot, shared by all three readings.
    for ix,v in enumerate(READINGS):
        out[v]=dict(words=len(words),strata=len(strata),edges=0,movable=0,inside_edges=0,
                    inside=0.,actual=0.,expected=0.,null=np.zeros(draws))
    for template,rows in sorted(strata.items()):
        n,width=len(rows),len(template)
        perms=[np.argsort(rng.random((draws,n)),axis=1) if n>1 else np.zeros((draws,1),dtype=int)
               for _ in range(width)]
        for ix,v in enumerate(READINGS):
            r=out[v]
            score=laws[v].weight
            cols=[[w[k][ix] for w in rows] for k in range(width)]
            internal=sum(score(a,b) for col in cols for s in col for a,b in pairwise(s))
            r["inside"]+=internal
            r["inside_edges"]+=sum(len(s)-1 for col in cols for s in col)
            simulated=np.zeros(draws)
            for k,(lcol,rcol) in enumerate(pairwise(cols)):
                # Only endpoint identities affect this junction score.
                left,li=np.unique([s[-1] for s in lcol],return_inverse=True)
                right,ri=np.unique([s[0] for s in rcol],return_inverse=True)
                table=np.array([[score(str(a),str(b)) for b in right] for a in left])
                r["actual"]+=float(table[li,ri].sum())
                r["expected"]+=float(np.bincount(li)@table@np.bincount(ri))/n
                r["edges"]+=n
                if np.any(np.abs(table-table[:,0,None]-table[0,:]+table[0,0])>1e-12):
                    r["movable"]+=n
                simulated+=table[li[perms[k]],ri[perms[k+1]]].sum(axis=1)
            if audit:
                for b in (0,draws-1):
                    literal=0.
                    for i in range(n):
                        full="".join(cols[k][perms[k][b,i]] for k in range(width))
                        literal+=sum(score(a,c) for a,c in pairwise(full))
                    assert abs(literal-internal-simulated[b])<1e-8
            r["null"]+=simulated
    for r in out.values():
        r["null"]=r["null"].tolist()
    return out


def summarize(groups):
    summary={}
    for v in READINGS:
        allrows=[r[v] for r in groups.values()]
        rows=[r for r in allrows if r["movable"]]
        totals={k:sum(r[k] for r in allrows) for k in ("words","edges","inside_edges","movable","actual","expected","inside")}
        if not rows:
            summary[v]=dict(**totals,groups=0,passes=False)
            continue
        values=np.array([(r["actual"]-r["expected"])/r["edges"] for r in rows])
        null=np.mean([(np.array(r["null"])-r["expected"])/r["edges"] for r in rows],axis=0)
        effect=float(values.mean())
        low=min([effect,*((values.sum()-values)/(len(values)-1))]) if len(values)>1 else effect
        p=float((1+(null>=effect-1e-10).sum())/(1+len(null)))
        summary[v]=dict(**totals,groups=len(rows),effect=effect,omit_min=float(low),upper_p=p,
                        passes=bool(len(rows)>=8 and totals["movable"]>=100 and low>.05 and p<.025))
    return summary
