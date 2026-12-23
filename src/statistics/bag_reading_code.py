"""Recover a productive sign converter from paired bags, with hidden word order."""
from collections import Counter,defaultdict
import numpy as np
from src.statistics import unanchored_reading_code as reading

MODELS=("RANK","LINE","WRONG_LINE","PAGE","WRONG_PAGE","TOTAL")


def distinct_groups(rows):
    support=defaultdict(set)
    for (g,p,k),counts in rows:
        for w in counts:
            support[w].add(g)
    return sorted(w for w,groups in support.items() if len(groups)>=2)


def compact(rows,alphabet):
    indices={w:i for i,w in enumerate(alphabet)}
    output=[]
    for counts in rows:
        pairs=[(indices[w],n) for w,n in counts.items() if w in indices]
        output.append((np.array([i for i,n in pairs],dtype=int),np.array([n for i,n in pairs],dtype=np.int64)))
    return output


def infer(xrows,yrows,source,target,audit):
    left=compact(xrows,source)
    right=compact(yrows,target)
    shared=np.zeros((len(source),len(target)),dtype=np.int64)
    total_x=np.zeros(len(source),dtype=np.int64)
    total_y=np.zeros(len(target),dtype=np.int64)
    for (i,x),(j,y) in zip(left,right,strict=True):
        total_x[i]+=x
        total_y[j]+=y
        if not len(i) or not len(j):
            continue
        if audit:
            # A shared count equals the sum of the shared occupied count levels.
            prev=0
            end=min(x.max(),y.max())
            for level in np.union1d(x,y):
                if level>end:
                    break
                shared[np.ix_(i[x>=level],j[y>=level])]+=level-prev
                prev=level
        else:
            shared[np.ix_(i,j)]+=np.minimum(x[:,None],y[None,:])
    if not len(source) or not len(target):
        return {}
    denom=total_x[:,None]+total_y
    assert np.all(denom>0) and denom.max()<1000000
    score=shared/denom
    rows=score.argmax(axis=1)
    cols=score.argmax(axis=0)
    anchors={}
    for i,j in enumerate(rows):
        if cols[j]!=i or 4*shared[i,j]<denom[i,j]:
            continue
        # Exact integer uniqueness for both extrema; 2*shared/denom must be >= 1/2.
        a,b=shared[i,j],denom[i,j]
        row_diff=a*denom[i]-b*shared[i]
        col_diff=a*denom[:,j]-b*shared[:,j]
        assert row_diff.min()==col_diff.min()==0
        if np.count_nonzero(row_diff==0)==np.count_nonzero(col_diff==0)==1:
            anchors[source[i]]=target[j]
    return anchors


def documents(keys,fg,eva):
    pagekeys=sorted({key[:2] for key in keys})
    locs=defaultdict(list)
    for key in keys:
        locs[key[:2]].append(key)
    xs,ys,wrong=[],[],[]
    px,py=[],[]
    for page in pagekeys:
        ids=sorted(locs[page])
        left=[Counter(fg[key]) for key in ids]
        right=[Counter(eva[key]) for key in ids]
        xs.extend(left)
        ys.extend(right)
        wrong.extend(right[1:]+right[:1])
        px.append(sum(left,Counter()))
        py.append(sum(right,Counter()))
    # A bijection of fitting pages that always breaks physical group identity.
    n=len(pagekeys)
    shifts=sorted(range(1,n),key=lambda k:(abs(2*k-n),k))
    shift=next(k for k in shifts if all(pagekeys[j][0]!=pagekeys[(j+k)%n][0] for j in range(n)))
    assert sum(xs,Counter())==sum(px,Counter()) and sum(ys,Counter())==sum(wrong,Counter())==sum(py,Counter())
    return dict(LINE=(xs,ys),WRONG_LINE=(xs,wrong),PAGE=(px,py),WRONG_PAGE=(px,py[shift:]+py[:shift]),
                TOTAL=([sum(px,Counter())],[sum(py,Counter())])),dict(pages=n,lines=len(keys),shift=shift,
                  singleton_pages=sum(len(v)==1 for v in locs.values()))


def sign_code(aligned,audit):
    votes,_=reading.candidates(aligned,audit)
    return {c:reading.best(row) for c,row in votes.items()}


def fold(books,folds,view,index,audit):
    fg,eva=books["FG_FSG"],books[view]
    shared=sorted(fg.keys()&eva.keys())
    keys=[k for k in shared if folds[k[0]]!=index]
    xs=distinct_groups((k,set(fg[k])) for k in keys)
    ys=distinct_groups((k,set(eva[k])) for k in keys)
    panels,log=documents(keys,fg,eva)
    rank=defaultdict(Counter)
    for k in keys:
        if len(fg[k])==len(eva[k]):
            for w,y in zip(fg[k],eva[k]):
                rank[w][y]+=1
    codes={"RANK":sign_code(rank,audit)}
    lexicons={}
    for model,(left,right) in panels.items():
        anchors=infer(left,right,xs,ys,audit)
        lexicons[model]=anchors
        codes[model]=sign_code({w:Counter({y:1}) for w,y in anchors.items()},audit)
    stocks=[{w for k,ws in book.items() if folds[k[0]]!=index for w in ws} for book in (fg,eva)]
    held=defaultdict(list)
    for k in shared:
        if folds[k[0]]!=index or len(fg[k])!=len(eva[k]):
            continue
        for w,y in zip(fg[k],eva[k]):
            if w in stocks[0] or y in stocks[1]:
                continue
            preds=["".join(codes[m].get(c,"?") for c in w) for m in MODELS]
            held[k[0]].append([*k[1:],w,y,*preds])
    return dict(held),dict(codes=codes,lexicons=lexicons,document_counts=log)


def evaluate(held,seed):
    groups=sorted(held)
    if len(groups)<2:
        return dict(decision="INSUFFICIENT",groups=len(groups))
    types=sorted({r[2] for rs in held.values() for r in rs})
    totals=np.array([[sum(r[3]==r[4+j] for r in held[g]) for j in range(len(MODELS))] for g in groups])
    sizes=np.array([len(held[g]) for g in groups])
    rates=totals/sizes[:,None]
    per_type=defaultdict(lambda:defaultdict(list))
    for i,g in enumerate(groups):
        for row in held[g]:
            per_type[row[2]][i].append([p==row[3] for p in row[4:]])
    variants=[rates.mean(axis=0),*((rates.sum(axis=0)-rates)/(len(groups)-1))]
    for cells in per_type.values():
        z=rates.copy()
        for i,rows in cells.items():
            n=sizes[i]-len(rows)
            z[i]=(totals[i]-np.sum(rows,axis=0))/n if n else np.nan
        variants.append(np.nanmean(z,axis=0))
    variants=np.array(variants)
    sample=np.random.default_rng(seed).integers(len(groups),size=(2000,len(groups)))
    draws=rates[sample].mean(axis=1)
    out={}
    supported=len(groups)>=8 and sizes.sum()>=80 and len(types)>=40
    for j,controls in ((1,[2,5]),(3,[4,5])):
        gain={MODELS[c]:dict(mean=float((rates[:,j]-rates[:,c]).mean()),minimum=float((variants[:,j]-variants[:,c]).min()),
                             interval=np.quantile(draws[:,j]-draws[:,c],[.025,.975]).tolist()) for c in controls}
        ci=np.quantile(draws[:,j],[.025,.975])
        absolute=variants[:,j].min()>.20 and ci[0]>.10
        contrast=all(r["minimum"]>.10 and r["interval"][0]>0 for r in gain.values())
        out[MODELS[j]]=dict(decision="INSUFFICIENT" if not supported else "CORRESPONDENCE_GAIN" if absolute and contrast else
                            "PRODUCTIVE_ONLY" if absolute else "UNRESOLVED",gains=gain,interval=ci.tolist(),
                            minimum=float(variants[:,j].min()))
    return dict(groups=len(groups),words=int(sizes.sum()),types=len(types),rates=rates.mean(axis=0).tolist(),panels=out)
