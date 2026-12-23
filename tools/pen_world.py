"""v1 synthetic lattice pen. This module and its random streams are private to the generator."""
import math,hashlib,random
import numpy as np
H,W=144,704
CONDITIONS='clean hand curve touch broken dirt clip decoy absent wrong duplicate adverse trap same stretch scale'.split()
def stream(*key):
    return random.Random(int(hashlib.sha256(repr(('ink1',*key)).encode()).hexdigest(),16))
def hand(r,hard):
    return [r.uniform(.82,1.25) if hard else r.uniform(.97,1.05),
            r.uniform(-.36,.36) if hard else r.uniform(-.09,.09),
            r.uniform(.83,1.17),r.uniform(.22,.48),r.uniform(.62,.96)]
def stroke(c,h,r,long=False):
    # Two strokes per class. Upper/lower extension belongs to the second stroke.
    wide,slant,tall,cross,thick=h
    w=max(6,round((8+c%3)*wide+r.uniform(-.75,.75)))
    height=round((8+c//6)*tall+r.uniform(-.4,.4))
    u=c//3;v=c%3
    leap=(9 if long else 4)+r.randrange(3)
    if u==0:
        a=np.linspace(0,2*math.pi,72)
        body=np.stack([.5+.5*np.cos(a),.5+.5*np.sin(a)],1)
    else:
        body=np.array({1:[(0,0),(cross,1),(1,0)],2:[(0,1),(cross,0),(1,1)],
          3:[(0,0),(0,1),(.85,.8),(.12,.1),(1,0)]}[u])
    ext=[[(.12,.2),(.12,1+leap/height),(.42,1+leap/height)],
         [(.86,.75),(.86,-leap/height),(.53,-leap/height)],
         [(.05,.52),(.95,.52)]][v]
    def pen(A):
        z=np.vstack([np.linspace(i,j,max(3,round(24*np.linalg.norm(i-j)))) for i,j in zip(A,A[1:])])
        y=-height*z[:,1];x=w*z[:,0]-slant*y
        return np.stack([x,y],1)
    a,b=pen(body),pen(np.array(ext));points=np.vstack((a,b))
    assert np.isfinite(points).all() and np.allclose(a[0],a[-1])==(u==0)
    assert (min(b[:,1])<-height)==(v==0) and (max(b[:,1])>0)==(v==1)
    assert np.ptp(a[:,0]+slant*a[:,1])>w-.01
    x,y=points.T
    i=x.round().astype(int);j=y.round().astype(int)
    pts=set(zip(i.tolist(),j.tolist()))
    for dx,dy in [(-1,0),(1,0),(0,1),(0,-1)]:
        ok=(x-i-dx)**2+(y-j-dy)**2<thick**2
        pts.update(zip((i[ok]+dx).tolist(),(j[ok]+dy).tolist()))
    x,y=np.array(sorted(pts)).T
    return x-x.min(),y
def word(r,n):return [r.randrange(12) for _ in range(n)]
def matches(lines,Q):
    return [(i,k) for i,L in enumerate(lines) for k in range(len(L)-7) if L[k:k+8]==Q]
def story(r,cond,Q):
    n=r.choice([3,4,5]);lines=[word(r,r.randrange(13,20)) for _ in range(n)]
    j=r.randrange(n);a=r.randrange(len(lines[j])-7)
    if cond=='clip':a=0
    if cond!='absent':
        lines[j][a:a+8]=Q
        if cond=='wrong':lines[j][a+4]=(Q[4]+3)%12
    if cond in ('duplicate','decoy'):
        l=(j+1)%n;z=r.randrange(len(lines[l])-7);lines[l][z:z+8]=Q
        if cond=='decoy':lines[l][z+1]=(Q[1]+1)%12
    assert len(matches(lines,Q))=={'duplicate':2,'absent':0,'wrong':0}.get(cond,1)
    return lines,j,a
def maskline(lines,j,a,h,r,cond,side,train=False):
    n=len(lines);height=34 if train else H
    spacing=r.randint(22,26) if cond!='curve' else r.randint(18,22)
    top=19 if train else (H-(n-1)*spacing)//2+4+r.randrange(-4,5)
    ink=np.zeros((height,W),np.uint8)
    rows=[]
    for k,L in enumerate(lines):
        y=top+k*spacing
        slope=r.uniform(-.075,.075) if cond=='curve' else r.uniform(-.012,.012)
        bend=r.uniform(2,5) if cond=='curve' else r.uniform(0,.85)
        phase=r.random()*math.pi
        x=r.randint(10,38);crowd=r.randrange(2)
        if cond=='clip' and k==j:x=-6
        parts=[];marks=[];bases=[]
        for i,c in enumerate(L):
            X,Y=stroke(c,h,r,cond=='curve')
            gap=r.randint(2,4)+crowd
            if cond=='touch':gap=r.choice([-2,-1,0,1,2,3])
            if k==j and a<=i<a+7 and not train:
                if i==a+3:
                    if cond=='same':gap=4
                    elif cond=='stretch':gap=4
                    elif cond=='scale':gap=4+side
                    elif cond=='touch':gap=-1 if not side else 5
                    else:gap=2+6*side
                elif cond=='scale':gap=2+4*side
                elif cond=='trap' and i==a+2:gap=13
            left=x;X=X+x;x=int(X.max()+1+gap)
            if cond=='stretch' and side:
                # Exact horizontal expansion with no holes.
                X=np.stack([X*2,X*2+1],1).ravel();Y=Y.repeat(2)
            pos=X//2 if cond=='stretch' and side else X
            if cond in ('clean','adverse') and side and k==j and i>a+3:
                pos=X-6 # translate without redrawing the suffix vertically
            yy=y+np.rint(slope*(pos-130)+bend*np.sin(pos/42+phase)).astype(int)
            Y=Y+yy
            clean=len(X)
            visible=(X>=0)&(Y>=0)&(X<W)&(Y<height)
            if cond=='broken' or (cond=='adverse' and side and k==j):
                visible&=Y!=int(np.median(yy))-3
            if cond=='adverse' and side and k==j and i in [a+3,a+4]:
                visible&=X>np.median(X)
            X=X[visible];Y=Y[visible]
            ink[Y,X]=1
            parts.append(dict(c=c,origin=[int(left),y],owner=(Y*W+X).tolist(),
                   legible=bool(len(X)>=.8*clean),retained=len(X),source=clean))
            if len(X):bases.append([int(np.median(X)),int(np.median(yy))-4])
            if cond=='dirt' and i<len(L)-1:
                X0=x-max(1,gap//2);Y0=y-3+r.randrange(-2,3)
                if 0<X0<W-1:ink[Y0-1:Y0+2,X0]=1
        rows.append(dict(parts=parts,track=bases))
    noise=r.randrange(9 if train else 39)
    for _ in range(noise):
        p=r.randrange(W);v=r.randrange(height)
        if cond=='stretch':
            if p<W//2:
                if side:ink[v,2*p:2*p+2]=1
                else:ink[v,p]=1
        else:ink[v,p]=1
    return ink,rows

def train(key):
    r=stream('learn',key);A=[];Y=[]
    for i in range(18):
        if not i%6:h=hand(r,False)
        L=list(range(12));r.shuffle(L)
        a,_=maskline([L],-1,-1,h,r,'learn',0,True)
        A.append(a);Y.append(L)
    return np.array(A),np.array(Y,dtype='int8')

def generate(key):
    trainX,trainY=train(key)
    test=[];truth=[]
    for cond in CONDITIONS:
        r=stream('query',key,cond);Q=word(r,8)
        shared=cond in ('clean','same','stretch','scale','adverse') or r.random()<.5
        for side in [0,1]:
            a=stream('page',key,cond,0 if shared else side)
            h=hand(a,cond in ('hand','curve','wrong'))
            lines,j,b=story(a,cond,Q)
            im,rows=maskline(lines,j,b,h,a,cond,side)
            test.append((im,Q))
            truth.append(dict(law=cond,side=side,shared=shared,hand=h,rows=rows,match=matches(lines,Q)))
    P=list(range(len(test)));stream('blind',key).shuffle(P)
    return (trainX,trainY,np.array([test[i][0] for i in P]),np.array([test[i][1] for i in P],dtype='int8')),[truth[i] for i in P]
