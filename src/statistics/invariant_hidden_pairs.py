"""Average all anonymous pair assignments, then match evidence between corpora."""
from collections import Counter,defaultdict
from itertools import combinations
from math import fsum
import numpy as np
from src.statistics import hidden_word_context as hidden


def frequency_bin(n):
    return min(5,n.bit_length()-1)


def face(rows,fit,audit=False):
    targets=defaultdict(list)
    for row in rows:
        for i,w in enumerate(row):
            role=0 if len(row)==1 else 1 if i==0 else 3 if i==len(row)-1 else 2
            context=[]
            if i:context.append((0,row[i-1]))
            if i+1<len(row):context.append((1,row[i+1]))
            targets[w].append((role,context))
    cells=defaultdict(list)
    for w,occ in targets.items():
        if fit.leaves[w]>=2:
            counts=Counter(r for r,c in occ)
            cells[len(w),w[0],w[-1],*(counts[i] for i in range(4))].append(w)
    # Retain the multiplicity histogram and separate exact inverse matching weight.
    totals=defaultdict(lambda:[0,0,0.,0.,0])
    excluded_cache={}
    roster=Counter()
    for members in cells.values():
        k=len(members)
        roster[k]+=1
        denominator=k-1 if k%2==0 else k
        for a,b in combinations(sorted(members),2):
            for w in (a,b):
                if w not in excluded_cache:excluded_cache[w]=fit.excluded(w)
            forbidden=excluded_cache[a]|excluded_cache[b]
            tracks=[[e for r,c in targets[w] for e in c if e[1] in fit.words and e[1] not in forbidden] for w in (a,b)]
            if not all(tracks):continue
            scores=hidden.question(fit,a,b,tracks,forbidden,audit)
            sizes=sorted(min(len(t),3) for t in tracks)
            counts=sorted(frequency_bin(fit.words[w]) for w in (a,b))
            seen=sum(bool(fit.bag[a][z] or fit.bag[b][z]) for track in tracks for _,z in track)
            events=sum(map(len,tracks))
            support=0 if not seen else 1 if 2*seen<=events else 2
            key=(*counts,*sizes,support,min(6,max(3,len(a))),denominator)
            tally=totals[key]
            tally[0]+=1
            tally[1]+=round(2*scores["credit"][0])
            tally[2]+=scores["bits"][0]
            tally[3]+=scores["bits"][1]
            tally[4]+=round(2*scores["credit"][1])
    return dict(cells=dict(sorted(roster.items())),
                tables=[[list(key),[n,credit,round(b,8),round(d,8),dc]] for key,(n,credit,b,d,dc) in sorted(totals.items())])


def groups_to_cells(groups,with_width):
    out=[]
    for g,pages in sorted(groups.items()):
        counts=defaultdict(lambda:np.zeros(5))
        for page in pages:
            for key,(n,credit,b,d,dc) in page["tables"]:
                den=key[-1]
                cell=tuple(key[:-1] if with_width else key[:-2])
                counts[cell]+=np.array([n,credit/2,b,d,dc/2])/den
        if counts:out.append(counts)
    return out


def matrices(groups,keys):
    arr=np.zeros((len(groups),len(keys),5))
    for i,group in enumerate(groups):
        for key,x in group.items():arr[i,keys[key]]=x
    group_total=arr[:,:,0].sum(axis=1)
    return arr/group_total[:,None,None],arr[:,:,0]


def common(left,right):
    """Group-weighted totals, rows are cells, first column is probability mass."""
    weights=np.minimum(left[:,0],right[:,0])
    use=weights>0
    overlap=weights.sum()
    if not overlap:return 0.,np.zeros(4),np.zeros(4)
    weights=weights[use]/overlap
    result=[weights @ (v[use,1:]/v[use,:1]) for v in (left,right)]
    return float(overlap),*result


def compare(native,reference,with_width,seed):
    groups=[groups_to_cells(c,with_width) for c in (native,reference)]
    if not all(groups):return dict(status="INSUFFICIENT_SUPPORT")
    keys={k:i for i,k in enumerate(sorted({k for gs in groups for g in gs for k in g}))}
    (a,an),(b,bn)=[matrices(gs,keys) for gs in groups]
    left,right=a.mean(axis=0),b.mean(axis=0)
    overlap,nat,ref=common(left,right)
    mask=(left[:,0]>0)&(right[:,0]>0)
    if not any(mask):return dict(status="INSUFFICIENT_SUPPORT",overlap=0.)
    weights=np.minimum(left[mask,0],right[mask,0])/overlap
    group_eff=[]
    for arr,mean in ((a,left),(b,right)):
        shares=(arr[:,mask,0]/mean[None,mask,0]) @ weights / len(arr)
        assert abs(sum(shares)-1)<1e-10
        group_eff.append(float(1/(shares@shares)))
    support=[float(n[:,mask].sum()) for n in (an,bn)]
    gain=float(ref[0]-nat[0])
    cases=[gain]
    for arr,base,other,isref in ((a,left,right,False),(b,right,left,True)):
        if len(arr)<2:continue
        for row in arr:
            om=(base*len(arr)-row)/(len(arr)-1)
            om[np.abs(om[:,0])<1e-15]=0
            ov,x,y=common(other,om) if isref else common(om,other)
            if ov:cases.append(float(y[0]-x[0]))
    rng=np.random.default_rng(seed)
    draws=[]
    for _ in range(999):
        ov,x,y=common(a[rng.integers(len(a),size=len(a))].mean(axis=0),b[rng.integers(len(b),size=len(b))].mean(axis=0))
        if ov:draws.append(y[0]-x[0])
    interval=np.quantile(draws,[.025,.975]).tolist() if draws else []
    if overlap<.35 or min(group_eff)<10 or min(support)<75 or len(draws)<950:status="INSUFFICIENT_SUPPORT"
    elif gain>.10 and min(cases)>.05 and interval[0]>.05:status="READABLE_ADVANTAGE"
    elif gain<-.10 and max(cases)<-.05 and interval[1]<-.05:status="MANUSCRIPT_ADVANTAGE"
    elif max(abs(x) for x in cases+interval)<.05:status="WITHIN_FIVE_POINTS"
    else:status="UNRESOLVED"
    return dict(status=status,groups=[len(a),len(b)],cells=len(keys),shared_cells=int(sum(mask)),overlap=overlap,
                weighted_groups=group_eff,expected_pairs_in_shared_cells=support,raw_accuracy=[left[:,1].sum(),right[:,1].sum()],
                native=nat.tolist(),readable=ref.tolist(),accuracy_difference=gain,omissions=[min(cases),max(cases)],
                fixed_score_interval=interval,bootstrap_draws=len(draws))
