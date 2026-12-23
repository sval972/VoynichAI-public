"""Instrument A. No imports from generator, scorer, case controllers or B."""
import numpy as np
def peaks(profile):
    z=np.convolve(profile,[1,2,3,4,4,3,2,1],mode='same')
    P=[]
    for j in np.argsort(-z):
        if z[j]<.27*z.max() or z[j]<80:break
        if all(abs(j-k)>=15 for k in P):P.append(int(j))
    return sorted(P)
def rows(page,straight=False):
    y,x=np.where(page)
    if not len(x):return []
    def hist(m):
        return np.bincount(np.clip(np.rint(y-m*(x-125)).astype(int),0,len(page)-1),minlength=len(page))
    slope=0 if straight else max(np.arange(-.08,.081,.01),key=lambda m:(np.convolve(hist(m),np.ones(4))**2).sum())
    centers=peaks(hist(slope));out=[]
    for j in centers:
        w=np.arange(page.shape[1]);mid=j+slope*(w-125)
        if not straight:
            A=[];B=[]
            for i in range(0,len(w),22):
                d=(y-mid[x]);p=d[(x>=i)&(x<i+27)&(abs(d)<8)]
                if len(p)>=12:A.append(i+12);B.append(float(np.median(p)))
            if A:mid+=np.interp(w,A,np.convolve(np.pad(B,1,mode='edge'),[.2,.6,.2],'valid'))
        out.append(np.rint(mid).astype(int))
    return out
def rectify(page,mid):
    iy=mid[None,:]+np.arange(-9,10)[:,None]
    return page[iy.clip(0,len(page)-1),np.arange(len(mid))]*(iy>=0)*(iy<len(page))
def splits(a):
    c=a.sum(0);i=np.where(c>=2)[0]
    if len(i)<2:return []
    # Blank runs or single-column specks between occupied parts.
    return [int(i[0])]+[int((x+y+1)//2) for x,y in zip(i,i[1:]) if y-x>1]+[int(i[-1]+1)]
def crops(a,U):
    L=[];V=[]
    for k in range(len(U)-1):
        for j in range(k+1,min(len(U),k+4)):
            u,v=U[k],U[j];r=a[:,u:v];x=np.where(r.sum(0)>=2)[0]
            if len(x)<3:continue
            l,h=int(x.min()+u),int(x.max()+1+u)
            if h-l>28:break
            # Per-column feature vector. 6 vertical and 6 horizontal bins.
            cy=int(np.median(np.where(a[:,l:h])[0]))
            sub=np.pad(a[:,l:h],((9,9),(0,0)))[cy:cy+18]
            z=sub[:,np.arange(12)*(h-l)//12].reshape(6,3,6,2).mean((1,3))
            V.append(np.r_[z.ravel(),(h-l)/25])
            L.append((k,j,l,h))
    return L,np.array(V)
def best(L,cost,N,whole=False):
    # Return two best distinct paths ending at any boundary. Whole requires both ends.
    d={i:[(0.,())] for i in ([0] if whole else range(N))}
    for z in cost:
        b={}
        for j,(u,v,l,h) in enumerate(L):
            if u not in d:continue
            b.setdefault(v,[]).extend((s+float(z[j]),p+(j,)) for s,p in d[u])
        d={i:sorted(b[i])[:2] for i in b}
    return sorted(z for i,a in d.items() if not whole or i==N-1 for z in a)[:2]
def costs(V,Q,M):
    return ((M[np.asarray(Q),None,:]-V[None,:,:])**2).sum(2)
def learn(X,Y):
    stock=[]
    for im,y in zip(X,Y):
        mid=np.full(im.shape[1],15)
        a=rectify(im,mid);U=splits(a);L,V=crops(a,U)
        if len(V):stock.append((L,V,y,len(U)))
    M=None
    for _ in range(3):
        Z=[[] for c in range(12)]
        for L,V,Q,n in stock:
            prior=np.array([.09*(v-u-1)+.012*(r-l-10)**2 for u,v,l,r in L])
            C=np.broadcast_to(prior,(len(Q),len(L))) if M is None else costs(V,Q,M)+prior*.5
            b=best(L,C,n,True)
            if b:
                for c,i in zip(Q,b[0][1]):Z[c].append(V[i])
        M=np.array([np.mean(z,axis=0) if z else np.zeros(37) for z in Z])
    return M,list(map(len,Z))
def decide(P,thresh,margin):
    if not P:return ['none',None,None]
    P.sort(key=lambda t:t[:3]);v,row,path,spans=P[0]
    score=[round(v,6),None if len(P)==1 else round(P[1][0]-v,6)]
    if v>thresh:return ['none',score,None]
    if len(P)>1 and P[1][0]-v<=margin:return ['ambiguous',score,None]
    return ['found',score,[row,spans]]
def locate(page,Q,model,tracks):
    M,counts=model
    if any(not counts[t] for t in Q):return ['untrained',None,None]
    out=[]
    for i,m in enumerate(tracks):
        a=rectify(page,m);U=splits(a);L,V=crops(a,U)
        if len(U)<9 or not len(V):continue
        C=costs(V,Q,M)+np.array([.10*(v-u-1) for u,v,l,h in L])
        for z,p in best(L,C,len(U)):
            out.append((z/8,i,p,[L[j][2:] for j in p]))
    result=decide(out,1.5,.035)
    if result[0]=='found' and len({r for v,r,_,_ in out if v<=1.5})>1:
        return ['ambiguous',result[1],None]
    return result
