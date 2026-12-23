"""Constructed numerical geometry. The key is separate from the visible tuple."""
from random import Random
from hashlib import sha256

REGIMES=('easy','steep','missing','blocks','multiple','cross','erased')

def invent(phase,book,name):
    assert phase in ('fixture','held') and name in REGIMES
    seed=sha256(f'graphic 20261222 v1|{phase}|{book}|{name}'.encode()).digest()
    rng=Random(seed)
    m=rng.randint(9,13)
    cuts=4 if name=='multiple' else 1
    pitch=rng.randint(24,30)
    width=rng.randint(20,28)
    boxes=[]
    extra=[]
    seg=[]
    key=[]
    truth=[]
    def add(v):
        assert v[2]>v[0]
        seg.append(v)
        return len(seg)-1
    for c in range(cuts):
        # Shortening rectangles creates varying numbers of portions.
        a=62+80*c
        boxes.append((a,0,a+width,(m-1-c)*pitch+pitch//2))
    end=cuts*80+66
    # Unbroken lines above and below the drawing.
    for y in (-pitch,(m+1)*pitch):
        add((rng.randint(0,18),y,end+rng.randint(-5,6),y+1,2))
    for k in range(m):
        active=[v for v in boxes if k*pitch+pitch<=v[3]]
        y=(k+1)*pitch
        sl=rng.randint(-2,2) if name!='steep' else rng.choice([-6,6])
        curve=rng.choice([-1,0,1])
        def at(x):
            return y+round(sl*(x-73)/20+curve*(x-73)**2/(600 if name=='steep' else 9000))
        left=rng.randint(0,18)
        right=end+rng.randint(-6,6)
        if k==0:
            # hanging initial at the outside margin
            extra.append((-7,2,13,2*pitch+2))
            left=16
        if k==1:left=max(left,17)
        points=[left]+[v[2]+rng.randint(1,5) for v in active]
        ends=[v[0]-rng.randint(1,5) for v in active]+[right]
        row=[]
        for q,(x,X) in enumerate(zip(points,ends)):
            if name=='missing' and rng.random()<.27:
                row.append(None)
                continue
            u=1 if name=='easy' else rng.randint(2,4)
            a=at(x)+rng.randint(-u,u)
            b=at(X)+rng.randint(-u,u)
            if name=='cross' and q==1 and k<6:
                a+=pitch if k%2==0 else -pitch
                b+=pitch if k%2==0 else -pitch
            if name=='erased' and k<6:
                # Two true baselines leave identical visible heights and very short stubs.
                a=b=(k//2*2+1)*pitch
                if q==0:x=X-5
                if q==1:X=x+5
                u=pitch
            row.append(add((x,a,X,b,u)))
        for c,box in enumerate(active):
            i,j=row[c:c+2]
            independent=name=='blocks' and k%3==0
            if not independent:truth.append((box,i,j))
            if i is not None:key.append((box,i,'L'))
            if j is not None:key.append((box,j,'R'))
    if name in ('blocks','missing','multiple','steep'):
        for k in (2,5):
            y=k*pitch+pitch//3
            i=add((26,y+1,58,y,3))
            key.append((boxes[0],i,'L'))
    # Widths and writing origin differ across artificial books.
    rng.shuffle(key)
    ids=list(range(len(seg)))
    rng.shuffle(ids)
    perm={i:k for k,i in enumerate(ids)}
    hidden=([(z,perm.get(i),perm.get(j)) for z,i,j in truth],
            [(z,perm[i],k) for z,i,k in key])
    obstacles=boxes+extra
    rng.shuffle(obstacles)
    return (tuple(seg[i] for i in ids),tuple(obstacles)),hidden
