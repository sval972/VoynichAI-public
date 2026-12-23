"""Recover a historical count key with unknown within-page line assignment."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import permutations
import json
import numpy as np
from src.statistics.expansion_endpoint_codes import assignment
from src.statistics.copiale_count_key import key_class, score


def stamp(c):
    return sha256(json.dumps(sorted(c.items()),ensure_ascii=True).encode()).digest()


def halves(rows,parity):
    bypage=defaultdict(list)
    for i,(p,x,y) in enumerate(rows):
        if p%2==parity:
            bypage[p].append(i)
    out={}
    for p,ids in sorted(bypage.items()):
        ids.sort(key=lambda i:sha256(f"E2336:{i}".encode()).digest())
        n=len(ids)//2
        if n:out[p]=(ids[:2*n:2],ids[1:2*n:2])
    return out


def pairing(cost,audit):
    costs=np.rint(cost*1e6).astype(np.int64).tolist()
    roof=max(max(row) for row in costs)+1
    weights={i:{j:roof-v for j,v in enumerate(row)} for i,row in enumerate(costs)}
    mapping,cert=assignment(weights)
    idx=[mapping[i] for i in range(len(costs))]
    assert sorted(idx)==list(range(len(costs))) and cert["cost"]==cert["dual"]
    if audit and len(idx)<=6:
        actual=sum(row[j] for row,j in zip(costs,idx))
        assert actual==min(sum(row[j] for row,j in zip(costs,p)) for p in permutations(range(len(idx))))
    return idx


def regress(a,y,audit):
    av=a.mean(axis=0)
    yv=y.mean(axis=0)
    x=a-av
    z=y-yv
    eye=np.eye(a.shape[1])
    if audit:
        b=np.linalg.lstsq(np.vstack((x,eye)),np.vstack((z,np.zeros((len(eye),y.shape[1])))),rcond=None)[0]
    else:
        b=np.linalg.solve(x.T@x+eye,x.T@z)
    pred=x@b+yv
    loss=float(np.square(pred-y).sum()+np.square(b).sum())
    return b,pred,loss


def fit_world(rows,parity,world,audit):
    a_ids=[]
    y_ids=[]
    slices=[]
    for p,(first,second) in halves(rows,parity).items():
        start=len(a_ids)
        selected=first if world=="same" else second
        for side,ids,accum in ((1,selected,a_ids),(2,first,y_ids)):
            # The two sides are ordered independently with no shared ID in the sort.
            accum.extend(sorted(ids,key=lambda i:(rows[i][side].total(),stamp(rows[i][side]))))
        slices.append(slice(start,len(a_ids)))
    codes=sorted({c for i in a_ids for c in rows[i][1]})
    letters=sorted({c for i in y_ids for c in rows[i][2]})
    a=np.array([[rows[i][1][c] for c in codes] for i in a_ids],dtype=float)
    y=np.array([[rows[i][2][c] for c in letters] for i in y_ids],dtype=float)
    counts=Counter()
    for i in a_ids:counts.update(rows[i][1])
    distinguishable=[]
    for sl in slices:
        for side,ids in ((1,a_ids[sl]),(2,y_ids[sl])):
            frequencies=Counter(stamp(rows[i][side]) for i in ids)
            distinguishable.append({i for i in ids if frequencies[stamp(rows[i][side])]==1})
    eligible=set.union(*(xs & ys for xs,ys in zip(distinguishable[::2],distinguishable[1::2])))
    def freeze(b,order,loss):
        mapping={}
        for code,vec in zip(codes,b):
            best=float(vec.max())
            mapping[code]=next(l for l,v in zip(letters,vec) if v>=best-1e-11) if best>.5+1e-11 else ""
        hits=[int(a_ids[i]==y_ids[j]) for i,j in enumerate(order)]
        return dict(mapping=mapping,objective=round(loss,5),line_pairs=len(order),
                    correct=sum(hits),unambiguous=len(eligible),
                    correct_unambiguous=sum(h for h,i in zip(hits,a_ids) if i in eligible))
    order=tuple(range(len(a)))
    bestloss=float("inf")
    seen=set()
    fits={}
    for step in range(41):
        if order in seen:break
        seen.add(order)
        b,pred,loss=regress(a,y[list(order)],audit)
        if step==0:fits["LENGTH"]=freeze(b,order,loss)
        if loss<bestloss-1e-7:
            fits["LATENT"]=freeze(b,order,loss)
            bestloss=loss
        if step==40:break
        new=[]
        for sl in slices:
            differences=pred[sl,None,:]-y[None,sl,:]
            new.extend(sl.start+j for j in pairing(np.square(differences).sum(axis=2),audit))
        order=tuple(new)
    fits["LATENT"]["visited"]=len(seen)
    if world=="same":
        positions={rid:j for j,rid in enumerate(y_ids)}
        oracle=[positions[rid] for rid in a_ids]
        b,_,loss=regress(a,y[oracle],audit)
        fits["ORACLE"]=freeze(b,oracle,loss)
    return fits,counts,a_ids


def evaluate(rows,parity,worlds,key):
    totals=Counter()
    for p,x,y in rows:
        if p%2!=parity:totals.update(x)
    common=[c for c in key if key_class(key[c])[0]=="letter" and
            all(counts[c]>=10 for fits,counts,ids in worlds.values())]
    report={}
    for world,(fits,counts,ids) in worlds.items():
        fitrows=[rows[i] for i in ids]+[r for r in rows if r[0]%2!=parity]
        for name,model in fits.items():
            good={c for c in common if model["mapping"][c]==key_class(key[c])[1]}
            detail=score(fitrows,parity,model,key)
            denom=sum(totals[c] for c in common)
            report[world+"_"+name]=dict(types=len(common), correct=len(good),
                type_rate=len(good)/len(common) if common else 0,held=denom,
                held_rate=sum(totals[c] for c in good)/denom if denom else 0,
                line_identified=model["correct_unambiguous"]/model["unambiguous"] if model["unambiguous"] else None,
                raw_line_correct=model["correct"],pair_count=model["line_pairs"],
                unambiguous=model["unambiguous"],known_classes_and_full_held=detail)
    a,d,l,o=[report[k] for k in ("same_LATENT","disjoint_LATENT","same_LENGTH","same_ORACLE")]
    metrics=("type_rate","held_rate")
    strong_oracle=len(common)>=20 and all(o[k]>=.7 for k in metrics)
    report["recover"]=strong_oracle and all(a[k]>=.7 and a[k]-d[k]>=.2 for k in metrics)
    report["assignment_gain"]=bool(strong_oracle and a["line_identified"] is not None and
                                   all(a[k]-l[k]>=.1 for k in (*metrics,"line_identified")))
    return report
