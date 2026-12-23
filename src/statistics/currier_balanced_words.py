"""Four-word allocations that cancel every independent style-specific position factor."""
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import exp,fsum,log,log2
import numpy as np
from src.statistics import currier_frame_swap as frames

PANELS=frames.PANELS
parent=frames.parent
project=frames.project


def inventories(table):
    result={}
    for key,frames_ in table.items():
        out=defaultdict(Counter)
        for (cell,(prefix,suffix)),letters in frames_.items():
            section,n,j,final=cell
            if j!=0:continue
            assert not prefix
            for c,count in letters.items():out[section,n,final][c+suffix]+=count
        result[key]=out
    return result


def pair_table(cells,audit):
    result=defaultdict(dict)
    for cell,words in cells.items():
        for a,b in combinations(sorted(words),2):
            if audit:
                signature=tuple("".join(sorted((x,y))) for x,y in zip(a,b))
            else:
                signature=tuple(x+y if x<y else y+x for x,y in zip(a,b))
            # A different complement exists only if at least two coordinates vary.
            if sum(x[0]!=x[1] for x in signature)<2:continue
            result[cell,signature][a,b]=words[a]*words[b]
    return result


def trained(tables,folds,excluded):
    words={s:defaultdict(Counter) for s in "AB"}
    for (g,s),cells in tables.items():
        if folds[g] not in excluded:
            for cell,c in cells.items():words[s][cell].update(c)
    total={}
    adjacent={}
    for s,cells in words.items():
        for cell,c in cells.items():
            total[s,cell]=c.total()
            a=Counter()
            for w,count in c.items():
                for j in range(len(w)-1):a[j,w[j:j+2]]+=count
            adjacent[s,cell]=a
    return words,total,adjacent


def signed_rate(ca,cb,na,nb,uniform):
    if min(na,nb)==0 or ca==cb==0:return 0.
    m=min(na,nb)
    shared=(ca+cb+uniform)/(na+nb+1)
    return log((m*ca/na+16*shared)/(m*cb/nb+16*shared))


def probabilities(fit,cell,p,q,k,audit):
    words,totals,adjacent=fit
    quartet=p+q
    assert len(set(quartet))==4
    n=cell[1]
    prevalence=[[words[s][cell][w] for w in quartet] for s in "AB"]
    sizes=[totals.get((s,cell),0) for s in "AB"]
    reduced=[size-sum(c) for size,c in zip(sizes,prevalence)]
    lexical=[]
    local=[]
    for i,w in enumerate(quartet):
        sign=1 if i<2 else -1
        lexical.append(sign*signed_rate(prevalence[0][i],prevalence[1][i],*sizes,k**(-n)))
        for j in range(n-1):
            pair=w[j:j+2]
            counts=[adjacent.get((s,cell),{}).get((j,pair),0)-sum(cnt for v,cnt in zip(quartet,c) if v[j:j+2]==pair)
                    for s,c in zip("AB",prevalence)]
            if audit:
                check=[sum(cnt for v,cnt in words[s][cell].items() if v not in quartet and v[j:j+2]==pair) for s in "AB"]
                assert counts==check
            assert min(counts)>=0
            local.append(sign*signed_rate(*counts,*reduced,k**-2))
    def capped(x):
        # Half the probability mass goes to an uninformative assignment.
        z=exp(-abs(x))
        prob=1/(1+z) if x>=0 else z/(1+z)
        return .25+.5*prob
    return capped(fsum(local)),capped(fsum(lexical))


def run(table,folds,k,audit,checkpoint):
    words=inventories(table)
    pairsets={key:pair_table(value,audit) for key,value in words.items()}
    all_rows=[]
    for fold_a in sorted(set(folds.values())):
        for fold_b in sorted(set(folds.values())):
            fit=trained(words,folds,{fold_a,fold_b})
            predict=lru_cache(maxsize=None)(lambda cell,p,q:probabilities(fit,cell,p,q,k,audit))
            part=[]
            for a,sa in sorted(words):
                if sa!="A" or folds[a]!=fold_a:continue
                aa=pairsets[a,sa]
                for b,sb in sorted(words):
                    if sb!="B" or a==b or folds[b]!=fold_b:continue
                    bb=pairsets[b,sb]
                    cases=defaultdict(lambda:np.zeros(6))
                    for key in sorted(aa.keys()&bb.keys()):
                        cell,signature=key
                        for p,pcount in aa[key].items():
                            for q,qcount in bb[key].items():
                                if p==q:continue
                                first,second=sorted((p,q))
                                if audit:
                                    assert all(sorted(v[j] for v in p)==sorted(v[j] for v in q) for j in range(cell[1]))
                                pred=predict(cell,first,second)
                                true=[x if p==first else 1-x for x in pred]
                                multiplicity=pcount*qcount
                                identity=sha256(" ".join(sorted(p+q)).encode()).hexdigest()
                                vals=[multiplicity,1,*[multiplicity*log2(2*x) for x in true],
                                      *[multiplicity*(1 if x>.5+1e-12 else 0 if x<.5-1e-12 else .5) for x in true]]
                                cases[identity]+=np.array(vals)
                    part.append(dict(a=a,b=b,folds=[fold_a,fold_b],cases={q:np.round(z,7).tolist() for q,z in sorted(cases.items())}))
            checkpoint(str(fold_a)+"_"+str(fold_b),part)
            all_rows.extend(part)
    return all_rows


def evaluate(records,seed):
    rows=[r for r in records if r["cases"]]
    if not rows:return dict(status="INSUFFICIENT_SUPPORT",pairs=0)
    totals=np.array([np.sum(list(r["cases"].values()),axis=0) for r in rows])
    def ratios(v):
        return v[:,2:]/v[:,:1]
    x=ratios(totals)
    def contrast(mean):
        a,b,c,d=mean
        return [a,b,a-b,c,d,c-d]
    full=contrast(x.mean(axis=0))
    loo=[full]
    gs=sorted({r[k] for r in rows for k in ("a","b")})
    fs=sorted({f for r in rows for f in r["folds"]})
    ia=np.array([gs.index(r["a"]) for r in rows])
    ib=np.array([gs.index(r["b"]) for r in rows])
    for keep in [*((ia!=i)&(ib!=i) for i in range(len(gs))),*(np.array([f not in r["folds"] for r in rows]) for f in fs)]:
        if keep.any():loo.append(contrast(x[keep].mean(axis=0)))
    sums=x.sum(axis=0)
    by_set=defaultdict(list)
    for i,r in enumerate(rows):
        for q,values in r["cases"].items():by_set[q].append((i,values))
    for changes in by_set.values():
        ii=np.array([i for i,v in changes])
        new=totals[ii]-np.array([v for i,v in changes])
        keep=new[:,0]>0
        n=len(x)-sum(~keep)
        if n:
            mean=(sums-x[ii].sum(axis=0)+ratios(new[keep]).sum(axis=0))/n
            loo.append(contrast(mean))
    low=np.min(loo,axis=0)
    high=np.max(loo,axis=0)
    rng=np.random.default_rng(seed)
    draws=[]
    for _ in range(2000):
        cnt=np.bincount(rng.integers(len(gs),size=len(gs)),minlength=len(gs))
        w=cnt[ia]*cnt[ib]
        if w.sum():draws.append(contrast(w@x/w.sum()))
    ci=np.quantile(draws,[.025,.975],axis=0) if draws else np.array([full,full])
    groups=[len({r[k] for r in rows}) for k in ("a","b")]
    sufficient=min(groups)>=8 and len(fs)>=4 and len(by_set)>=25 and totals[:,1].sum()>=100 and len(draws)>=1900
    wins=[bool(sufficient and low[i]>.02 and low[3+i]>.53 and ci[0,i]>0) for i in (0,1)]
    if not sufficient:status="INSUFFICIENT_SUPPORT"
    elif wins[0] and low[2]>.02 and low[5]>.02 and ci[0,2]>0:status="ADJACENT_PREFERRED"
    elif wins[1] and high[2]<-.02 and high[5]<-.02 and ci[1,2]<0:status="LEXICAL_PREFERRED"
    elif any(wins):status="BEYOND_POSITIONAL_FACTORS"
    else:status="UNRESOLVED"
    return dict(status=status,gains_pass=wins,pairs=len(rows),groups=groups,folds=fs,quartets=len(by_set),
                occurrences=int(totals[:,0].sum()),case_directions=int(totals[:,1].sum()),means=full,
                omission_low=low.tolist(),omission_high=high.tolist(),fixed_score_interval=ci.tolist())
