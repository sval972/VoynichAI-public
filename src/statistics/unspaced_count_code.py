"""Learn transcription correspondences from paired character-count vectors without training spaces."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import accumulate
import numpy as np


def counts(lines):
    symbols=sorted(set("".join(lines)))
    index={c:i for i,c in enumerate(symbols)}
    mat=np.zeros((len(lines),len(symbols)),dtype=np.int64)
    for i,s in enumerate(lines):
        for c,n in Counter(s).items():
            mat[i,index[c]]=n
    return mat,symbols


def ridge_start(a,y):
    # Fraction-free elimination of the positive-definite integer normal equations.
    gram=a.T@a+np.eye(a.shape[1],dtype=np.int64)
    rhs=a.T@y
    m=np.concatenate((gram,rhs),axis=1).tolist()
    d=a.shape[1]
    prev=1
    for k in range(d-1):
        pivot=m[k][k]
        assert pivot>0
        for i in range(k+1,d):
            scale=m[i][k]
            for j in range(k+1,len(m[i])):
                num=m[i][j]*pivot-scale*m[k][j]
                val,rem=divmod(num,prev)
                assert rem==0
                m[i][j]=val
            m[i][k]=0
        prev=pivot
    z=[[Fraction() for _ in range(y.shape[1])] for _ in range(d)]
    for i in reversed(range(d)):
        for j in range(y.shape[1]):
            rhs_i=m[i][d+j]-sum(m[i][k]*z[k][j] for k in range(i+1,d))
            z[i][j]=Fraction(rhs_i,m[i][i])
    return np.array([[max(0,min(4,round(v))) for v in row] for row in z],dtype=np.int64)


def fit_counts(a,y,audit):
    frequent=sorted(range(a.shape[1]),key=lambda i:(-int(a[:,i].sum()),i))
    candidates=[]
    zero=np.zeros((a.shape[1],y.shape[1]),dtype=np.int64)
    for order,initial in ((frequent,zero),(list(reversed(frequent)),zero),(frequent,ridge_start(a,y))):
        table=initial.copy()
        residual=y-a@table
        losses=[]
        for _ in range(16):
            changed=False
            for i in order:
                use=a[:,i]>0
                x=a[use,i,None]
                remaining=residual[use]+x*table[i]
                options=np.stack([np.abs(remaining-k*x).sum(axis=0) for k in range(5)])
                best=options.argmin(axis=0)
                if audit:
                    for j,k in enumerate(best):
                        v=remaining[:,j]
                        score=np.abs(v-k*x[:,0]).sum()
                        if k>0: assert np.abs(v-(k-1)*x[:,0]).sum()>score
                        if k<4: assert np.abs(v-(k+1)*x[:,0]).sum()>=score
                if not np.array_equal(best,table[i]):
                    residual[use]=remaining-x*best
                    table[i]=best
                    changed=True
            loss=int(np.abs(residual).sum())
            assert not losses or loss<=losses[-1]
            losses.append(loss)
            if not changed:break
        assert np.array_equal(y-a@table,residual)
        candidates.append(((loss,int(table.sum()),tuple(table.flat)),table,losses))
    _,table,losses=min(candidates,key=lambda item:item[0])
    return table,losses


def wrong_order(target):
    classes=defaultdict(list)
    for i,s in enumerate(target):
        classes[len(s)].append(i)
    order=list(range(len(target)))
    for ids in classes.values():
        shift=len(ids)//2
        for pos,i in enumerate(ids):
            order[i]=ids[(pos+shift)%len(ids)]
    return order


def bag(word):
    return "".join(sorted(word))


def order_tables(source,target,letters,audit):
    needed=defaultdict(set)
    for val in letters.values():
        needed[len(val)].add(val)
    mono=defaultdict(Counter)
    for y in target:
        for size,forms in needed.items():
            if not size:continue
            for i in range(len(y)-size+1):
                seg=y[i:i+size]
                key=bag(seg)
                if key in forms:
                    mono[key][seg]+=1
    paired=defaultdict(Counter)
    usable=0
    for x,y in zip(source,target,strict=True):
        lens=[len(letters[c]) for c in x]
        if sum(lens)!=len(y):continue
        usable+=1
        ends=list(accumulate(lens))
        starts=[0]+ends[:-1]
        for i,c in enumerate(x):
            seg=y[starts[i]:ends[i]]
            if audit:
                assert seg==y[len(y)-sum(lens[i:]):len(y)-sum(lens[i+1:])]
            if bag(seg)==letters[c]:paired[c][seg]+=1
    def choose(v,fallback):
        return min(v,key=lambda s:(-v[s],s)) if v else fallback
    target_only={c:choose(mono[val],val) for c,val in letters.items()}
    aligned={c:choose(paired[c],target_only[c]) for c in letters}
    return target_only,aligned,usable


def train(source,target,audit,wrong=False):
    a,source_signs=counts(source)
    y,target_letters=counts(target)
    order=wrong_order(target) if wrong else list(range(len(target)))
    matrix,losses=fit_counts(a,y[order],audit)
    letters={c:"".join(t*int(k) for t,k in zip(target_letters,row)) for c,row in zip(source_signs,matrix)}
    target_only,aligned,usable=order_tables(source,[target[i] for i in order],letters,audit)
    return dict(bag=letters,mono=target_only,paired=aligned,losses=losses,rows=len(target),
                shifted=sum(i!=j for i,j in enumerate(order)),length_fit=usable)


def render(w,code):
    if any(c not in code for c in w):
        return None
    return "".join(code[c] for c in w)


def fold(books,folds,view,held,audit):
    src,tgt=books['FG_FSG'],books[view]
    shared=sorted(src.keys() & tgt.keys())
    keys=[k for k in shared if folds[k[0]]!=held]
    source=["".join(src[k]) for k in keys]
    target=["".join(tgt[k]) for k in keys]
    true=train(source,target,audit)
    wrong=train(source,target,audit,True)
    # Vocabulary and word ranks are used only for evaluation after both fits.
    seen_x={w for k,row in src.items() if folds[k[0]]!=held for w in row}
    seen_y={w for k,row in tgt.items() if folds[k[0]]!=held for w in row}
    rows=[]
    for k in shared:
        if folds[k[0]]!=held or len(src[k])!=len(tgt[k]):continue
        for i,(w,t) in enumerate(zip(src[k],tgt[k])):
            if w in seen_x or t in seen_y:continue
            mono=render(w,true['mono'])
            paired=render(w,true['paired'])
            control=render(w,wrong['bag'])
            rows.append(dict(key=k,rank=i,source=w,target=t,matched_bag=mono is not None and bag(mono)==bag(t),
                    wrong_bag=control is not None and bag(control)==bag(t),mono=mono==t,paired=paired==t,
                    differs=mono!=paired,multiletter=any(len(set(true['bag'].get(c,'')))>=2 for c in w)))
    return rows,dict(matched=true,control=wrong)


def summarize(rows):
    by_group=defaultdict(Counter)
    for r in rows:
        c=by_group[r['key'][0]]
        c['n']+=1
        for name in ('matched_bag','wrong_bag','mono','paired','differs','multiletter'):c[name]+=r[name]
    if not by_group:return dict(n=0,groups=0,qualified=False)
    totals=sum(by_group.values(),Counter())
    out=dict(totals)
    out['groups']=len(by_group)
    exact={}
    for name,baseline in [('matched_bag',None),('bag_gain','wrong_bag'),('paired',None),('order_gain','mono')]:
        primary={'bag_gain':'matched_bag','order_gain':'paired'}.get(name,name)
        fractions=[Fraction(c[primary]-(c[baseline] if baseline else 0),c['n']) for c in by_group.values()]
        avg=sum(fractions)/len(fractions)
        worst=min([avg]+[(sum(fractions)-v)/(len(fractions)-1) for v in fractions if len(fractions)>1])
        exact[name]=(avg,worst)
        out[name+'_mean']=float(avg)
        out[name+'_omission']=float(worst)
    out['qualified']=totals['n']>=150 and len(by_group)>=12 and exact['matched_bag'][1]>Fraction(1,2) and exact['bag_gain'][1]>Fraction(1,5)
    out['ordered_recovery']=out['qualified'] and exact['paired'][1]>Fraction(1,2)
    out['paired_order_advantage']=out['ordered_recovery'] and totals['differs']>=30 and exact['order_gain'][1]>Fraction(1,20)
    return out
