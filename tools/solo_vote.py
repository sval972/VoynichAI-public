"""Only unordered queries and isolated fitting cells. Ranks by exact integer arithmetic."""
import sys,math,hashlib
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import solo_frame as a
from solo_limits import mean
def seed(*k):return int.from_bytes(hashlib.sha256(repr(('solo1',*k)).encode()).digest(),'big')
def sign(x):return int(x>0)-int(x<0)
def single(rows):
    cells=defaultdict(list)
    for r in rows:
        for s,t in a.group(r).items():
            if len(t)==1:cells[a.single_key(r,s)].append(t[0])
    return [a.Bag(*k,*map(tuple,zip(*sorted(t)))) for k,t in sorted(cells.items())]
def answers(rows,E):
    # Independent order channel. No single labels here.
    truth={}
    for r in rows:
        for i,w in enumerate(r.slots[1:-1],1):
            if not w:continue
            ii=[j for j,t in enumerate(r.slots[1:-1],1) if t and a.shape(w)==a.shape(t)]
            if len(ii)==2 and i==ii[0] and w!=r.slots[ii[1]]:
                z=r.slots[ii[1]]
                k=((r.page,a.num(r),r.kind),len(r.slots),tuple(ii),tuple(sorted((w,z))))
                assert k not in truth
                truth[k]=1 if w<z else -1
    assert set(truth)=={d.event for d in E} and len(E)==len(truth)
    return [truth[d.event] for d in E]
def permuted(B,tag):
    # An independent uniform order of the sorted bag per cell per replicate.
    table={};movement=np.zeros(199,dtype=int)
    for b in B:
        if len(set(b.labels))<2:continue
        u=sorted(set(b.labels))
        ix={w:j for j,w in enumerate(u)}
        z=np.array([ix[w] for w in b.labels])
        rng=np.random.default_rng(seed('disrupt',tag,a.key(b)))
        x=rng.permuted(np.broadcast_to(np.sort(z),(199,len(z))),axis=1)
        assert (np.sort(x,axis=1)==np.sort(z)).all()
        movement+=(x!=z).sum(axis=1)
        table[a.key(b)]=(ix,np.vstack([z,x]))
    return table,dict(movable=sum(len(b.labels) for b in B if len(set(b.labels))>1),changed=movement.tolist())
def lookup(B):
    index=defaultdict(set)
    for i,b in enumerate(B):
        for w in b.labels:index[w].add(i)
    return index
def source(B,index,fold,pair,n=None):
    u,v=pair
    return [B[i] for i in sorted(index[u]&index[v]) if B[i].fold!=fold and (n is None or n==B[i].n)]
def totals(b,pair,table):
    u,v=pair
    if table is None:
        return [sum(sign(j-i) for i,x in zip(b.slots,b.labels) if x==u for j,y in zip(b.slots,b.labels) if y==v)]
    ix,orders=table[a.key(b)]
    positions=np.array(b.slots)
    pos=lambda w:positions[np.where(orders==ix[w])[1]].reshape(len(orders),-1)
    return np.sign(pos(v)[:,None,:]-pos(u)[:,:,None]).sum(axis=(1,2)).tolist()
def forecast(cells,pair,table):
    # The fold was filtered on entry. No double line, address or slot is supplied.
    if not cells:return None
    pages=Counter(b.page for b in cells)
    sheets=Counter(dict((b.page,b.sheet) for b in cells).values())
    parts=[]
    for b in cells:
        x=totals(b,pair,table)
        n=math.prod(b.labels.count(w) for w in pair)*pages[b.page]*sheets[b.sheet]
        parts.append((x,n,b.sheet))
    denom=math.lcm(*(d for _,d,h in parts))
    c=Counter()
    sums=[0]*len(parts[0][0])
    for x,n,h in parts:
        c[h]+=F(x[0],n)
        for j,v in enumerate(x):sums[j]+=v*(denom//n)
    assert F(sums[0],denom)==sum(c.values())
    return [sign(k) for k in sums],{h:str(v) for h,v in c.items()}
def direct(B,pair,table):
    # Independent cross-products and explicit fractions. Sign of earlier canonical u.
    if not B:return None
    u,v=pair
    slow={}
    for b in B:
        if table is not None:
            ix,T=table[a.key(b)]
            U,V=ix[u],ix[v]
        else:T=[b.labels];U,V=pair
        def win(row):
            a0=[i for i,w in zip(b.slots,row) if w==U]
            b0=[i for i,w in zip(b.slots,row) if w==V]
            return F(sum((j>i)-(i>j) for i in a0 for j in b0),len(a0)*len(b0))
        slow[b.sheet,b.page,b.n]=list(map(win,T))
    ret=[]
    for l in range(len(T)):
        page=defaultdict(list);sheet=defaultdict(list)
        for (h,p,n),x in slow.items():page[h,p].append(x[l])
        for (h,p),v0 in page.items():sheet[h].append(mean(v0))
        ret.append(sign(mean(mean(z) for z in sheet.values())))
    return ret,{h:str(mean(z)) for h,z in sheet.items()} if len(T)==1 else direct(B,pair,None)[1]
def panel(B,E,table=None,same=False,audit=False):
    index=lookup(B);cache={}
    out=[]
    for d in E:
        k=d.fold,d.pair,d.n if same else None
        if k not in cache:
            fit=source(B,index,*k)
            assert all(x.sheet!=d.sheet and x.fold!=d.fold for x in fit)
            cache[k]=forecast(fit,d.pair,table)
            if audit:
                reference=[b for b in B if b.fold!=d.fold and set(d.pair)<=set(b.labels) and (not same or b.n==d.n)]
                assert cache[k]==direct(reference,d.pair,table)
        out.append(cache[k])
    return out
def package(B,E,tag,strict=None,audit=False):
    table,movement=permuted(B,tag)
    z=dict(full=panel(B,E,table,audit=audit),movement=movement,
           reduced=panel([b for b in B if a.q(b.sheet)!='q20'],[d for d in E if a.q(d.sheet)!='q20'],audit=audit))
    if strict!=None:
        z.update(same=panel(B,E,same=True,audit=audit),strict=panel(strict,[d for d in E if d.rule=='strict'],audit=audit))
    return z
def assign(B,arm,j):
    out=[]
    for b in B:
        if arm=='fair':
            labels=list(b.labels)
            np.random.default_rng(seed('fair',j,a.key(b))).shuffle(labels)
        else:
            rev=arm=='sheet' and seed('sheet',j,b.sheet)%2==1
            labels=sorted(b.labels,key=lambda w:seed('rank',j,w),reverse=rev)
            # Random order within tied positions. No effect on any positional vote.
            for t in sorted(set(b.slots)):
                m=b.slots.count(t)
                if m>1:
                    i=b.slots.index(t)
                    z=labels[i:i+m]
                    np.random.default_rng(seed('equal',j,a.key(b),t)).shuffle(z)
                    labels[i:i+m]=z
        out.append(a.replace(b,labels=tuple(labels)))
    return out
def invented_orders(E,arm,j):
    y=[]
    for d in E:
        u,v=d.pair
        r=seed('coin',j,d.event)
        if arm in ('fair','single'):
            y.append(1 if r<2**255 else -1)
        else:
            delta=sign(seed('rank',j,v)-seed('rank',j,u))
            if arm=='sheet' and seed('sheet',j,d.sheet)%2:delta=-delta
            y.append(delta if 10*r<(6 if arm=='weak' else 9)*2**256 else -delta)
    return y
