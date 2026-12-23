"""Independent literal substring/barrier oracle; no production graph import."""
from fractions import Fraction as F
from functools import lru_cache

def literal_edges(book,tokens,rate):
    sizes=sorted({len(g) for g in book});n=sum(len(t)+1 for t in tokens);nodes=[[] for _ in range(n+1)];offset=0
    for ti,text in enumerate(tokens):
        end=offset+len(text)
        for pos in range(len(text)):
            for size in sizes:
                if pos+size>len(text):continue
                for plain in book.get(text[pos:pos+size],()):
                    dest=offset+pos+size;ch=(F(1) if dest==n-1 else F(17,36)) if len(plain)==1 else F(19,36)
                    if dest<end:ch*=rate
                    if ch:nodes[offset+pos].append((dest,plain,ch))
        barrier=F(1) if ti==len(tokens)-1 else 1-rate
        if barrier:nodes[end].append((end+1,'',barrier))
        offset=end+1
    return nodes,n

def numeric(book,tokens,rate,weights,targets,length=None):
    if length is not None and (type(length)is not int or length<0):raise ValueError('optional literal supplied length')
    nodes,n=literal_edges(book,tokens,rate)
    @lru_cache(None)
    def factor(h,p):
        w=F(1)
        for a in p:w*=weights[tuple((h+a)[-3:])];h=(h+a)[-2:]
        return w,h
    dp=[{} for _ in nodes];dp[0]['',0]=(1,F(1),F(1),1)
    for i in range(n):
        for (h,L),(c,m,b,k) in dp[i].items():
            for dest,p,ch in nodes[i]:
                if length is not None and L+len(p)>length:continue
                f,last=factor(h,p);f*=ch;state=(last,L+len(p));nc,nm,nb,nk=dp[dest].get(state,(0,F(0),None,0));s=b*f
                if nb is None or s>nb:nb=s;nk=k
                elif s==nb:nk+=k
                dp[dest][state]=(nc+c,nm+m*f,nb,nk)
    terminal=[v for (h,L),v in dp[n].items() if length is None or L==length];count=sum(v[0] for v in terminal);mass=sum((v[1] for v in terminal),F(0));best=max((v[2] for v in terminal),default=None);bestcount=sum(v[3] for v in terminal if v[2]==best);target_masses=[]
    for target in targets:
        if target is None or length is not None and len(target)!=length:target_masses.append(F(0));continue
        forward=[{} for _ in nodes];forward[0][0]=F(1)
        for i in range(n):
            for j,m in forward[i].items():
                for dest,p,ch in nodes[i]:
                    if j+len(p)<=len(target) and target.startswith(p,j):f,last=factor(target[max(0,j-2):j],p);k=j+len(p);forward[dest][k]=forward[dest].get(k,F(0))+m*f*ch
        target_masses.append(forward[n].get(len(target),F(0)))
    return count,mass,best,bestcount,target_masses
