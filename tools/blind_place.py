"""Anonymous 2-D locator. Only a flattened strip, rank, symbol order and clean prototype book."""
import sys,json,base64
import numpy as np

def unpack(shape,data):
    h,w=shape
    return np.unpackbits(np.frombuffer(base64.b64decode(data,validate=True),np.uint8))[:h*w].reshape(h,w)
def find(a,row):
    # Five line strips. Pick a common slant by maximizing mass in five separated body bands.
    h,w=a.shape
    yy,xx=np.nonzero(a)
    best=None
    for rise in range(-20,21,2):
        delta=np.rint((np.arange(w)-w//2)*rise/w).astype(int)
        hist=np.bincount(yy+16-delta[xx],minlength=h+32)
        f=np.convolve(hist,[1,2,3,4,5,6,6,6,5,4,3,2,1],mode='same')
        peaks=[]
        for _ in range(5):
            p=int(f.argmax())
            peaks.append((p,int(f[p])))
            f[max(0,p-12):p+13]=0
        val=(sum(b for p,b in peaks),-abs(rise))
        if best is None or val>best[0]:best=val,sorted(peaks),delta
    _,peaks,d=best
    if not peaks[0][1] or min(v for p,v in peaks)<max(v for p,v in peaks)*.20:return None
    c=peaks[row][0]-16+d
    return c

def match(a,c,t):
    # Translate the template without changing its width. No reward for blank columns.
    h,w=t.shape
    offsets=np.arange(a.shape[1]-w+1)
    xx=offsets[:,None]+np.arange(w)
    padded=np.pad(a,((h,h),(0,0)))
    yy=(c[offsets]+h-h//2)[:,None,None]+np.arange(h)[None,:,None]
    width=a.shape[1]
    best=np.full(width,-1000000,dtype=int)
    ink=int(t.sum())
    for dy in range(-3,4):
        part=padded[yy+dy,xx[:,None,:]]
        same=np.sum(part*t,axis=(1,2),dtype=np.int32)
        extra=np.sum(part,axis=(1,2),dtype=np.int32)-same
        cost=5*(ink-same)+extra
        score=(2*ink-cost)*100//ink
        best[offsets]=np.maximum(best[offsets],score)
    return best

def ordered(A):
    # State x admits origins strictly before x. Each symbol can be skipped for zero credit.
    n,w=A.shape
    def prefix(M):
        F=np.zeros((n+1,w+1),dtype=int)
        for i in range(n):
            F[i+1,1:]=np.maximum(F[i,1:],np.maximum.accumulate(F[i,:-1]+M[i]))
        return F
    P=prefix(A)
    S=prefix(A[::-1,::-1])[::-1,::-1]
    optimum=P[-1,-1]
    assert optimum==S[0,0]
    result=[]
    for i in range(n):
        leave=(P[i]+S[i+1]).max()
        winners=np.where(P[i,:-1]+A[i]+S[i+1,1:]==optimum)[0]
        result.append(int(winners[0]) if leave<optimum and len(winners)==1 else None)
    return result

def locate(v):
    if set(v)!={'shape','flat','row','order','templates'}:raise ValueError
    a=unpack(v['shape'],v['flat'])
    row=v['row']
    order=v['order']
    T=[unpack(*t) for t in v['templates']]
    n=len(order)
    out=dict(row=None,shape=[None]*(n-1),linear=[None]*(n-1))
    c=find(a,row)
    if c is None:return out
    out['row']=[int(c[0]),int(c[-1])]
    scores={i:match(a,c,T[i]) for i in sorted(set(order))}
    X=ordered(np.stack([scores[i] for i in order]))
    for i in range(n-1):
        if X[i] is not None and X[i+1] is not None:
            out['shape'][i]=[X[i]+T[order[i]].shape[1],X[i+1]]
    q=np.where((a*(abs(np.arange(a.shape[0])[:,None]-c)<=4)).sum(0)>=3)[0]
    if len(q)>=2:
        lo,hi=int(q[0]),int(q[-1]+1)
        for i in range(1,n):
            pos=round(lo+(hi-lo)*i/n)
            out['linear'][i-1]=[pos,pos]
    return out

if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    for line in sys.stdin.buffer:
        print(json.dumps(locate(json.loads(line)),sort_keys=True,separators=(',',':')))
