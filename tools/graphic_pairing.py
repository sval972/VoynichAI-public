"""Two methods. Visible inputs only: unordered segment endpoints (x,y,X,Y,error) and rectangles."""
from fractions import Fraction as F
from collections import Counter

def matrix(segments,box):
    l,t,r,b=box
    w=r-l
    assert w>0 and t<b
    L=[]
    R=[]
    for i,(x,y,X,Y,u) in enumerate(segments):
        assert X>x and u>0
        if 0<=l-X<=w and t-u<=Y<=b+u:L.append(i)
        if 0<=x-r<=w and t-u<=y<=b+u:R.append(i)
    def extrap(i):
        x,y,X,Y,u=segments[i]
        return F(y)+F((l+r-2*x)*(Y-y),2*(X-x))
    h={i:extrap(i) for i in L+R}
    # No positional tie-break by ordering of the input.
    m=Counter(h[i] for i in L)
    n=Counter(h[i] for i in R)
    L=sorted((i for i in L if m[h[i]]==1),key=h.get)
    R=sorted((i for i in R if n[h[i]]==1),key=h.get)
    cost={}
    for i in L:
        for j in R:
            drift=F(segments[j][0]-segments[i][2],10)
            radius=segments[i][4]+segments[j][4]+drift
            cost[i,j]=1-abs(h[i]-h[j])/radius
    return L,R,cost,h

def mutual(L,R,cost,h):
    def pick(i,side):
        vals=[(abs(h[i]-h[j]),j) for j in side]
        if not vals:return None
        best=min(v for v,j in vals)
        picks=[j for v,j in vals if v==best]
        return picks[0] if len(picks)==1 else None
    return {(i,j) for i in L for j in R if cost[i,j]>0 and pick(i,R)==j and pick(j,L)==i}

def globalmatch(L,R,cost):
    # Intersection of optimal edge sets. Duplicate gap paths cannot force a match.
    prev=[(F(0),set()) for _ in range(len(R)+1)]
    for i in L:
        row=[(F(0),set())]
        for k,j in enumerate(R):
            options=[prev[k+1],row[k]]
            value,forced=prev[k]
            if cost[i,j]>0:options.append((value+cost[i,j],forced|{(i,j)}))
            v=max(a for a,b in options)
            row.append((v,set.intersection(*(s for a,s in options if a==v))))
        prev=row
    return prev[-1]

def infer(segments,boxes):
    outputs=[set(),set()]
    for box in boxes:
        L,R,c,h=matrix(segments,box)
        for out,answer in zip(outputs,[mutual(L,R,c,h),globalmatch(L,R,c)[1]]):
            out.update((box,i,j) for i,j in answer)
    return outputs
