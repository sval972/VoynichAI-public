import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opens_mask import *
from opens_F import weights,cells
def distribution(a,m):
    R=[Counter({0:1})]+[Counter() for _ in a]
    for j,x in enumerate(a):
        for i in range(j,-1,-1):
            for z,b in R[i].items():R[i+1][z+x]+=b
    assert sum(R[m].values())==math.comb(len(a),m)
    return R[m]
def moments(d):
    return [F(sum(v*x**j for x,v in d.items()),sum(d.values())) for j in range(5)]
def add(a,b):
    return [sum(math.comb(k,j)*a[j]*b[k-j] for j in range(k+1)) for k in range(5)]
def verify():
    for a in [[0],[2,0,-2],[3,1,-1,-3],[2,-2,2,-2,0]]:
        for m in range(len(a)+1):
            l=distribution(a,m)
            assert l==Counter(sum(x*v for x,v in zip(y,a)) for y in itertools.product((0,1),repeat=len(a)) if sum(y)==m)
    d=distribution([2,0,-2],1);e=distribution([3,1,-1,-3],2)
    assert add(moments(d),moments(e))==moments(Counter(x+y for x in d.elements() for y in e.elements()))
def run(G):
    a=weights(G['T'],G['E']);D=math.lcm(*(x.denominator for x in a))
    groups=Counter(tuple(int(a[i]*D) for i in K) for K in cells(G) if len(K)>1)
    full=[];M=[1,0,0,0,0];z2=z4=0
    base=[F()]*3;res=Counter()
    for A,count in sorted(groups.items()):
        n=len(A);res[n]+=count
        for m in range(n+1):
            d=distribution(A,m);values=moments(d)
            # Direct comparison of all pairs, repeated site uses shared.
            ref=Counter()
            for bits in itertools.product(range(2),repeat=n):
                if sum(bits)==m:
                    v=sum(i-j for i,j in itertools.combinations(bits,2))*A[0]//(n-1)
                    ref[v]+=1
            assert d==ref
            if m==n//2:
                for j in range(count):
                    M=add(M,values)
                    z4+=values[4]+6*z2*values[2];z2+=values[2]
        full.append([A,count,[distribution(A,m) for m in range(n+1)]])
        for i,c in enumerate(A):
            p=F(1,2)+F(1,5)*F(n-1-2*i,n-1)
            u=F(7,10) if i==0 else F(1,2)-F(1,5*(n-1))
            v=F(3,10) if i==n-1 else F(1,2)+F(1,5*(n-1))
            for j,x in enumerate([p,u,v]):base[j]+=F(c*count,D)*x
    assert base[1]==base[2] and M==[1,0,z2,0,z4]
    return dict(den=D,sizes=res,factors=full,moments=[str(F(x,D**i)) for i,x in enumerate(M)],effects=list(map(float,base)))
if __name__=='__main__':
    safe();verify()
    z={w:run(g) for w,g in get('maskF').items()}
    for w,v in z.items():print(w,v['sizes'],v['effects'],list(map(lambda x:float(F(x)),v['moments'])))
    put('moments',z)
