"""V. Invented offset indicators in 0, 1, ?. No manuscript reader."""
from collections import defaultdict
import sys,time,itertools,math,json
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'reports/length_stock'
FIELDS=('exact','links','A_only','B_only','forced','ways','right_min','right_max','left_min','left_max','net_min','net_max')
def symbol(a,b):return 'X' if a==b=='1' else 'A' if a=='1' else 'B' if b=='1' else '.'
def runinfo(side,n):
    h=n//2
    if not h:return (0,0,0,0,1,0,0),set()
    odd=n%2
    return (0,h,0,0,h+1,0,h) if odd else (0,h,0,0,1,h*int(side=='A'),h*int(side=='A')),set() if odd else set(range(0,n,2))
def finish(z,F):
    x,k,a,b,w,l,h=z
    return (x,k,a-k,b-k,len(F),w,l,h,k-h,k-l,2*l-k,2*h-k)
def binary(t):
    i=0;links=0;ways=1;low=high=0;fixed=set()
    while i<len(t):
        if t[i] not in 'AB':i+=1;continue
        j=i+1
        while j<len(t) and t[j] in 'AB' and t[j]!=t[j-1]:j+=1
        (_,h,_,_,w,l,u),F=runinfo(t[i],j-i)
        links+=h;ways*=w;low+=l;high+=u
        fixed.update((i+r,t[i]) for r in F)
        i=j
    return finish((t.count('X'),links,t.count('A'),t.count('B'),ways,low,high),fixed),fixed
def options(x):return '01' if x=='?' else x
def bounds(a,b):
    if a is None or b is None:return None
    if len(a)!=len(b) or set(a+b)-set('01?'):raise ValueError
    # State = last exclusive label and length of open alternating path.
    # Preserve coordinate extrema across completions, and common forced edges.
    zero=(0,0,0,0,0,1,0,0,0,0,0,0)
    states={('',0):(zero,zero,set(),1)}
    for i,(x,y) in enumerate(zip(a+'0',b+'0')):
        new={}
        for (last,n),(lo,hi,S,count) in states.items():
            for j,k in itertools.product(options(x),options(y)):
                t=symbol(j,k)
                if t in 'AB' and n and t!=last:
                    key=(t,n+1);v=zero;T=S
                else:
                    first=last if n%2 else ('A' if last=='B' else 'B')
                    (_,h,_,_,w,l,u),F=runinfo(first,n)
                    v=finish((int(t=='X'),h,(n+int(first=='A'))//2,(n+int(first=='B'))//2,w,l,u),F)
                    T=S|{(i-n+r,first) for r in F}
                    key=(t,1) if t in 'AB' else ('',0)
                def add(z):return tuple(m*r if e==5 else m+r for e,(m,r) in enumerate(zip(z,v)))
                L,H=add(lo),add(hi)
                if key in new:
                    l0,h0,T0,c0=new[key]
                    new[key]=(tuple(map(min,l0,L)),tuple(map(max,h0,H)),T0&T,count+c0)
                else:new[key]=L,H,T,count
        states=new
    return states['',0]
def oracle(t):
    A=[i for i,c in enumerate(t) if c=='A'];B=[i for i,c in enumerate(t) if c=='B']
    for k in range(min(len(A),len(B)),-1,-1):
        opt=[{(min(i,j),'A' if i<j else 'B') for i,j in zip(u,v)} for u in itertools.combinations(A,k)
             for v in itertools.combinations(B,k) if all(abs(i-j)==1 for i,j in zip(u,v))]
        if opt:
            F=set.intersection(*opt)
            r=[sum(k=='A' for _,k in p) for p in opt]
            return (t.count('X'),k,len(A)-k,len(B)-k,len(F),len(opt),min(r),max(r),k-max(r),k-min(r),2*min(r)-k,2*max(r)-k),F
def check():
    for n in range(8):
        for v in itertools.product('.ABX',repeat=n):
            t=''.join(v);assert binary(t)==oracle(t)
    for n in range(5):
        for v in itertools.product('01?',repeat=2*n):
            a=''.join(v[:n]);b=''.join(v[n:])
            r=[]
            for w in itertools.product(*map(options,v)):
                r.append(oracle(''.join(symbol(i,j) for i,j in zip(w[:n],w[n:]))))
            assert bounds(a,b)==(tuple(map(min,zip(*(s for s,F in r)))),tuple(map(max,zip(*(s for s,F in r)))),set.intersection(*(F for s,F in r)),len(r))
    assert bounds(None,'11') is None and binary('AXB')[0][1]==0
def receipt():
    out={}
    for k,n in [(7,39),(11,64),(3,96),(1,96)]:
        a=''.join('?' if i%k==0 else '1' if i%5==0 else '0' for i in range(n))
        b=''.join('?' if i%k==0 else '1' if i%4==0 else '0' for i in range(n))
        s=time.perf_counter();lo,hi,F,c=bounds(a,b)
        out[str((n,k))]=dict(seconds=time.perf_counter()-s,completions=c,lo=lo,hi=hi,forced=sorted(F))
        assert c==2**(a+b).count('?')
    return out
if __name__=='__main__':
    assert __debug__
    check();print('oracle checks passed')
    if sys.argv[1:]==['write']:
        z=receipt()
        with (D/'long.json').open('x') as file:json.dump(z,file)
        print(z)
