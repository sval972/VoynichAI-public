"""Instrument B. Direct registration of height-normalized visual exemplars."""
import numpy as np
def rows(page):
    # Separate straight histograms and peak suppression. No A positions.
    z=np.convolve(page.sum(1),np.ones(9),'same');a=[]
    while max(z)>max(70,.38*page.sum(1).max()*7):
        j=int(np.argmax(z));a.append(j);z[max(0,j-14):j+15]=0
    return [np.full(page.shape[1],x) for x in sorted(a)]
def pieces(page,y):
    a=page[max(0,int(y)-10):int(y)+11]
    c=a.sum(0)
    # Reject isolated specks only. Segmentation on projection troughs.
    live=(c>0)&(np.convolve(c,[1,1,1],'same')>=4)
    j=np.flatnonzero(live)
    return [(int(x[0]),int(x[-1]+1)) for x in np.split(j,np.flatnonzero(np.diff(j)>1)+1) if len(x)>=3],a
def desc(a,l,h):
    p=a[:,l:h]
    u=np.flatnonzero(p.sum(1))
    if not len(u):return np.zeros(102)
    v=p[u[0]:u[-1]+1]
    # Silhouette centered on its bounding rectangle, and row/column totals.
    z=v[np.ix_(np.arange(10)*len(v)//10,np.arange(8)*(h-l)//8)].astype(float)
    f=np.r_[z.ravel(),z.mean(1)*2,z.mean(0)*2,len(v)/3,(h-l)/3,
            np.argmax(p.sum(1))/6,(u[0]+u[-1])/10]
    return f/np.linalg.norm(f)
def learn(X,Y):
    Z=[[] for _ in range(12)]
    for page,Q in zip(X,Y):
        L,a=pieces(page,len(page)//2-2)
        if len(L)!=len(Q):continue
        for c,(l,r) in zip(Q,L):Z[c].append(desc(a,l,r))
    return [np.array(z) for z in Z],list(map(len,Z))
def locate(page,Q,model,tracks):
    Z,counts=model
    if any(not counts[t] for t in Q):return ['untrained',None,None]
    P=[]
    for i,m in enumerate(tracks):
        L,a=pieces(page,m[0])
        if len(L)<8:continue
        V=np.array([desc(a,l,r) for l,r in L])
        # Max cosine to any same-class exemplar, then sum over eight consecutive proposals.
        J=np.array([np.max(V@Z[t].T,axis=1) for t in Q])
        for j in range(len(L)-7):
            P.append((float(J[np.arange(8),j+np.arange(8)].mean()),i,L[j:j+8]))
    if not P:return ['none',None,None]
    P.sort(reverse=True);s,i,r=P[0]
    score=[round(s,6),None if len(P)==1 else round(s-P[1][0],6)]
    if s<.915:return ['none',score,None]
    if len(P)>1 and s-P[1][0]<=.03:return ['ambiguous',score,None]
    return ['found',score,[i,r]]
