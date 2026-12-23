"""Exact population bounds. Inventions only. No files or numerical libraries."""
from math import factorial
from time import process_time
import sys

# Units 1/100000. Caution: these are sufficient ceilings, not optima.
OWN={20:25618,51:25241,60:25203}
D=100000


def net(m,cap,kind):
    # Expand in Bernstein(p,m) by conditioning on the number i of latent
    # hits. Then use Bernstein(r,d), conditional on j of d default tosses.
    d=m+1
    fac=[factorial(i) for i in range(d+1)]
    def fall(k,h):
        return fac[k]//fac[k-h] if k>=h else 0
    a=fac[d]
    out=[[-4*cap*a]*(d+1)]
    for i in range(1,m+1):
        row=[]
        for j in range(d+1):
            b=d-j
            g=(j*fall(b,i)+b*fall(j,i))*fac[d-i-1]
            if kind=='own':
                x=y=0
            elif kind=='shared':
                y=fall(b,i)*fac[d-i]
                x=b*fac[d-1]
            else:
                assert kind=='disjoint'
                y=x=a
            row.append(D*(4*g-2*y+x)-4*cap*a)
        out.append(row)
    return out


def half(row):
    # de Casteljau at 1/2. Omit a common positive denominator 2**degree.
    hi=[]
    lo=[]
    while row:
        lo.append(row[0]<<(len(row)-1))
        hi.append(row[-1]<<(len(row)-1))
        row=[x+y for x,y in zip(row,row[1:])]
    return lo,hi[::-1]


def bernstein(m,cap,kind,stop):
    todo=[(net(m,cap,kind),0,0)]
    leaves=depth=0
    while todo:
        a,p,r=todo.pop()
        if process_time()>stop or p+r>38 or leaves>3000:
            raise TimeoutError((m,kind,'unresolved'))
        if max(map(max,a))<=0:
            leaves+=1
            depth=max(depth,p+r)
            continue
        if any(row[i]>0 for row in (a[0],a[-1]) for i in (0,-1)):
            raise ValueError((m,kind,'violating corner'))
        if (m<<r)>(2<<p):
            for block in zip(*(half(row) for row in zip(*a))):
                todo.append((list(zip(*block)),p+1,r))
        else:
            for block in zip(*(half(row) for row in a)):
                todo.append((block,p,r+1))
    return leaves,depth


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=3:
        raise SystemExit(2)
    start=process_time()
    lo,hi=map(int,sys.argv[1:])
    assert 20<=lo<=hi<=60 and hi-lo<=10
    for m in range(lo,hi+1):
        tests=[(24000,'shared'),(24000,'disjoint')]
        if m in OWN:
            tests.append((OWN[m],'own'))
        print(m,[bernstein(m,c,t,start+30) for c,t in tests],round(process_time()-start,3),flush=True)
