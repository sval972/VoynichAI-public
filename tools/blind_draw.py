"""Original binary brush fixtures. Hidden layers and assessments stay with the generator."""
import base64,random
import numpy as np

W,H=332,156
STROKE=2
# Core spans rows 8..17, with a reference center at row 13. Extended heights reach 0..25.
def alphabet():
    out=[]
    for code,w in enumerate([10,14,12,10,16,14,12,14]):
        a=np.zeros((26,w),np.uint8)
        def v(x,y,z):a[y:z,x:x+2]=1
        def h(x,y,z):a[y:y+2,x:z]=1
        if code==0: # open bowl
            v(0,8,18);h(0,16,w);v(w-2,10,17);h(0,8,5)
        if code==1:
            v(0,1,17);h(0,8,w-2);v(w-2,8,18);h(4,16,w)
        if code==2:
            h(0,8,w);v(0,9,14);h(0,12,w);v(w-2,13,25);h(2,16,w)
        if code==3:
            h(0,8,w);h(0,16,w);v(4,9,17)
        if code==4: # rightward upper overhang
            v(0,9,18);h(0,8,11);v(9,0,18);h(9,0,w);h(0,16,10)
        if code==5:
            h(0,8,8);v(0,8,16);h(0,14,w);v(w-2,8,26);h(3,24,w)
        if code==6:
            v(0,8,18);v(5,8,18);v(10,8,18);h(0,8,w);h(0,16,w)
        if code==7:
            h(0,16,w);v(0,8,18);v(6,8,18);v(w-2,2,18);h(5,2,w)
        assert a[:,0].any() and a[:,-1].any()
        out.append(a)
    return out

PROTOS=alphabet()
def pack(a):return base64.b64encode(np.packbits(a)).decode('ascii')
def picture(plane,i,order):
    return dict(flat=pack(plane),shape=list(plane.shape),row=i,order=order,
                templates=[[list(t.shape),pack(t)] for t in PROTOS])

def draw(condition,seed):
    """Each yield is a public object and the private answer. Only the target row changes as specified."""
    rng=random.Random(seed)
    clean=condition=='clean'
    pitch=rng.choice([25,26]) if clean else rng.randint(15,18)
    slope=0 if clean else rng.choice([-16,-12,-8,8,12,16])
    row=rng.randint(1,3)
    base=H//2+rng.randint(-3,3)
    plane=np.zeros((H,W),np.uint8)
    def put(canvas,t,x,y):
        h,w=t.shape
        assert 0<=x<=W-w and h//2<=y<=H-h//2
        canvas[y-13:y+13,x:x+w]|=t
    def center(k,x):
        return base+(k-2)*pitch+round(slope*(x-W//2)/W)
    for k in range(5):
        if k==row:continue
        x=rng.randint(12,28)
        while x<W-23:
            t=PROTOS[rng.randrange(8)]
            y=center(k,x)+rng.choice([-1,0,1])
            put(plane,t,x,y)
            x+=t.shape[1]+rng.randint(1,7)
    n=rng.randint(10,13)
    order=[rng.randrange(8) for _ in range(n)]
    if condition=='repeated':
        c=rng.choice([1,3,6])
        order[2:n-2]=[c]*(n-4)
    j=rng.randrange(2,n-3)
    if condition=='contact':order[j:j+2]=[4,1]
    gaps=[rng.randint(1,10) for _ in range(n-1)]
    gaps[j+1]=rng.randint(7,11)
    if condition=='contact':
        for u in range(0,n-1,3):gaps[u]=0
        gaps[j]=-4
        gaps[j+1]=8
        # A neighboring pair meets on its shared body row.
        order[:2]=[6,6]
    size=sum(PROTOS[o].shape[1] for o in order)+sum(gaps)
    x=rng.randint(12,23)
    if size+x>=W:x=W-size-2
    assert x>0
    orig=[]
    for u,o in enumerate(order):
        y=center(row,x)+(0 if clean else rng.choice([-1,0,1]))
        orig.append((x,y))
        if u<n-1:x+=PROTOS[o].shape[1]+gaps[u]
    if condition=='contact':orig[1]=(orig[1][0],orig[0][1])
    # Perturbation masks do not depend on the hidden membership flag.
    if not clean:
        for _ in range(44):plane[rng.randrange(H),rng.randrange(W)]=1
    missing=rng.randrange(1,n-1)
    marks=[bool(rng.randrange(2)) for _ in gaps]
    for change in (0,1):
        canvas=plane.copy()
        truth=[]
        for i,(x,y) in enumerate(orig):
            if condition!='distractor' and i==j+1:x+=change*2*STROKE
            t=PROTOS[order[i]]
            yy,xx=np.where(t>0)
            pts=tuple(zip((xx+x).tolist(),(yy+y-13).tolist()))
            truth.append(dict(origin=(x,y),occupied=pts))
            if not (condition=='damage' and i==missing):put(canvas,t,x,y)
        if condition=='damage':
            u=(missing+3)%(n-1)
            x,y=orig[u]
            put(canvas,PROTOS[2],x+6,y-2)
        if condition=='distractor' and change:
            x,y=orig[j+1]
            # Extra intruding mark touches the region above the right body.
            canvas[y-13:y+2,x-2:x]=1
            canvas[y-4:y-2,x-5:x+2]=1
        ref=[center(row,k) for k in (0,W-1)]
        yield picture(canvas,row,order),dict(bodies=truth,baseline=ref,j=j,marks=marks[:j]+[bool(change)]+marks[j+1:])

def ambiguous():
    # Exactly one of the identical middle components belongs to the reading.
    order=[0,1,6,7,3,5]
    outputs=[]
    for chosen,extra in [(130,160),(160,130)]:
        c=np.zeros((H,W),np.uint8)
        truth=[]
        for i in range(5):
            for u,x in enumerate([40,80,chosen,210,236,260,extra]):
                t=PROTOS[(order+[6])[u]]
                c[17+24*i:43+24*i,x:x+t.shape[1]]|=t
                if i==2 and u<6:
                    yy,xx=np.where(t>0)
                    truth.append(dict(origin=(x,78),occupied=tuple(zip((xx+x).tolist(),(yy+65).tolist()))))
        outputs.append((picture(c,2,order),dict(bodies=truth,baseline=[78,78],marks=[False]*5,j=1)))
    return outputs
