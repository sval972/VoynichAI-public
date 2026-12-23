"""Distance to equiwidth choices."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from or_engine import *
arms=['null','plant','template']
def edit(x,y):
    cost=list(range(len(y)+1))
    for i,a in enumerate(x,1):
        v=[i]
        for j,b in enumerate(y,1):v.append(min(cost[j]+1,v[-1]+1,cost[j-1]+(a!=b)))
        cost=v
    return cost[-1]
def roster(R):
    return sorted((a,i,j) for a,r in R.items() if r['z'] for i,j,c in choices(r,R[step(a)]) if c=='keep')
def words(R,O,arm,i):
    stream={};V={};T={}
    for a in sorted({k for k,t,j in O}|{step(k) for k,t,j in O}):
        r=R[a];p=r['p'];x=starts(r)
        if p not in stream:
            v=sd('A',i,p);stream[p]=''.join(v.choice('abcd') for _ in range(max(sum(t['L'])+len(t['L']) for t in R.values() if t['p']==p)))
        for tag,L in [('upper',V),('lower',T)]:
            g=sd('A',i,a,tag)
            L[a]={t:(stream[p][x[t]:x[t]+r['L'][t]] if arm=='template' else ''.join(g.choice('abcd') for _ in range(r['L'][t]))) for t in r['I']}
    for a,t,j in O:
        if arm=='plant' and sd('A',i,a,t).randrange(2):
            n=len(T[step(a)][t]);T[step(a)][t]=(V[a][j]*n)[:n]
    return V,T
def prep(R,O,V,T):
    U=sorted(set(a for a,i,j in O))
    idx=[(a,t) for a in U for t in R[a]['I']]
    slots={v:i for i,v in enumerate(idx)}
    groups=list(group(range(len(idx)),lambda m:(idx[m][0],len(V[idx[m][0]][idx[m][1]]))).values())
    active={t:L for L in groups for t in L}
    G=[L for L in groups if len(L)>1]
    names=[V[a][t] for a,t in idx]
    H=[R[a]['h'] for a,t,j in O]
    L=[];Y=[]
    for a,t,j in O:
        b,c=slots[a,t],slots[a,j];assert c in active[b]
        w=T[step(a)][t];m=max(len(w),len(names[b]))
        Y.append({i:edit(names[i],w) for i in active[b]})
        L.append((b,c,m))
    den=math.lcm(*(m for b,c,m in L));wt,d=weights(H)
    P=[(b,c,dd,x*(den//m)) for (b,c,m),dd,x in zip(L,Y,wt)]
    nums=[(dd[b]-dd[c])*(den//m) for (b,c,m),dd in zip(L,Y)]
    mov=sum(len(z) for z in G if len(set(names[t] for t in z))>1)
    def shuffle(g):
        I=list(range(len(names)))
        for z in G:
            v=z.copy();g.shuffle(v)
            for h,t in zip(z,v):I[h]=t
        return F(sum(x*(p[I[b]]-p[I[c]]) for b,c,p,x in P),d*den),sum(names[h]!=names[t] for h,t in enumerate(I))
    return nums,den,H,shuffle,mov,len(names)
def detail(R,O,V,common):
    A=[];Y=[];H=[];K=[]
    last={p:max(r['n'] for r in R.values() if r['p']==p) for p in {r['p'] for r in R.values()}}
    for a,t,j in O:
        u=R[a];l=R[step(a)]
        b=V[a][t];c=V[a][j];w=V[step(a)][t]
        n=max(len(w),len(b));d=edit(b,w);e=edit(c,w);f=edit(b,c)
        assert abs(d-e)<=min(len(w),f)
        H.append(u['h'])
        A.append([a,t,j,d,e,f])
        Y.append([F(d-e,n),1-F(e,n),1-F(d,n),d-e,int(e==0),int(d==0),int(e==1),int(d==1),
                  F(2*(d>e)+(d==e),2),F(min(len(w),f),n)])
        K.append(['all',u['z'],u['h'],q(u['h']),'hand '+u['d'],'section '+u['section'],u['label'],'earlier' if j<t else 'later',
                  'equal' if len(w)==len(b) else 'other','strict' if u['strict'] and l['strict'] else 'spacing',
                  'terminal' if l['end'] else 'nonterminal','last' if last[u['p']]==l['n'] else 'not last',
                  'common' if (a,t,j) in common else 'unique'])
    by=group(range(len(O)),lambda r:step(O[r][0]))
    C=Counter(H)
    part={b:sum(Y[r][0]/C[H[r]] for r in x)/len(C) for b,x in by.items()}
    top=sorted(part,key=part.get,reverse=True)[:5]
    return dict(choices=A,groups=breakdown(H,Y,K),row={b:float(v) for b,v in part.items()},largest=top,
                without5=summarize([h for i,h in enumerate(H) if step(O[i][0]) not in top],
                [v[0] for i,v in enumerate(Y) if step(O[i][0]) not in top])['mean'])
def fun(M,arm,i):
    real=arm=='real';Z={};J={w:roster(R) for w,R in M.items()}
    if real:_,_,data=project('A')
    for w,R in M.items():
        O=J[w]
        if real:V=T=data[w]
        else:V,T=words(R,O,arm,i)
        nums,den,H,shuffle,mov,n=prep(R,O,V,T)
        g=sd('A',i,w,arm,'disrupt')
        draws,m=zip(*(shuffle(g) for _ in range(199 if real else 39)))
        z=assess('A',H,nums,den,draws,list(m),real)
        z.update(movable=mov,pool=n)
        if real:
            z.update(detail(R,O,V,set.intersection(*(set(x) for x in J.values()))))
            z['used']={a:{str(t):V[a][t] for t in R[a]['I']} for a in sorted({a for a,t,j in O}|{step(a) for a,t,j in O})}
        Z[w]=z
    return Z
def fixture():
    test_scope()
    assert edit('tata','taa')==edit('btaa','taa')==1 and edit('tata','btaa')==2
    R={'s.1':dict(h='q1-1',I=[1,2]),'s.2':{}}
    V={'s.1':{1:'xxx',2:'aaa'},'s.2':{1:'aa'}}
    x,d,h,shuffle,m,n=prep(R,[('s.1',1,2)],V,V)
    assert x==[2] and d==3 and m==2
    assert {shuffle(sd('A',i)) for i in range(50)}=={(F(2,3),0),(-F(2,3),2)}
if __name__=='__main__':run('A',arms,fun,fixture)
