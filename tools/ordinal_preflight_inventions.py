"""Position diagnostic. Accept only masked lengths and generate every sign here."""
import itertools,json,math,random,sys,time,statistics,hashlib
from collections import Counter,defaultdict
from pathlib import Path
from fractions import Fraction as F
P=Path(__file__).resolve().parents[1]/'reports/ordinal_preflight'
laws=['stationary','drift','template','copy']

def load():
    s=(P/'capacity.json').read_bytes()
    assert hashlib.sha256(s).hexdigest()=='2342925989cbfc347c2ee6e650ea43f19562f8396ac81285f4d7176b7da9d875'
    return {k:d['layout'] for k,d in json.loads(s).items() if k in ('IT','ZL')}

def generate(pairs,r,law):
    def base(j,t=0):
        if r.random()<.6:return r.randrange(8)
        return j%4+4*(t>0 and r.random()<t)
    out=[]
    for (n,a,d),(l,b,e) in pairs:
        assert d==e and 0<=a<b<=d
        if law=='template':
            hidden=[base(i) for i in range(max(n,l))]
            def read(m):return [hidden[i] if r.random()<math.sqrt(.1) else base(i) for i in range(m)]
            x,y=read(n),read(l)
        else:
            x=[base(i,a/d if law=='drift' else 0) for i in range(n)]
            y=[x[i] if law=='copy' and i<n and r.random()<.1 else base(i,b/d if law=='drift' else 0) for i in range(l)]
        out.append((x,y))
    return out

def quick(pairs):
    # Numerators use twice the difference. Sum over all partners via index counts.
    L=min(len(z) for p in pairs for z in p)
    m=len(pairs)
    assert m>=2 and L>=9
    counts=[[0]*8 for _ in range(L)]
    for a,b in pairs:
        for i in range(3,L-3):counts[i][b[i]]+=1
    original=total=0
    for a,b in pairs:
        for i in range(4,L-4):
            z=a[i]
            original+=2*(z==b[i])-(z==b[i-1])-(z==b[i+1])
            total+=2*counts[i][z]-counts[i-1][z]-counts[i+1][z]
    return F(original,2*(L-8)),F(total-original,2*(L-8)*(m-1))

def matrix(pairs):
    L=min(map(len,itertools.chain.from_iterable(pairs)))
    def term(a,b):
        return F(sum(2*sum(v==w for v,w in zip(a[4:L-4],b[4+t:L-4+t],strict=True))*f
                     for t,f in ((0,1),(-1,F(-1,2)),(1,F(-1,2)))),2*(L-8))
    return [[term(a,b) for _,b in pairs] for a,_ in pairs]

def orders(n):
    # Derangements via inclusion-exclusion, independently checked by recurrence.
    a=math.factorial(n)
    d=sum((-1)**i*(a//math.factorial(i)) for i in range(n+1))
    x,y=1,0
    for i in range(2,n+1):x,y=y,(i-1)*(x+y)
    assert d==y
    return a,d

def check(pairs,exhaust):
    a,b=quick(pairs)
    C=matrix(pairs)
    m=len(C)
    assert a==sum(C[i][i] for i in range(m))
    assert b==sum(sum(row)-row[i] for i,row in enumerate(C))/(m-1)
    if exhaust:
        vals=[]
        for p in itertools.permutations(range(m)):
            t=sum(C[i][j] for i,j in enumerate(p))
            vals.append((t,all(i!=j for i,j in enumerate(p))))
        assert orders(m)==(len(vals),sum(d for _,d in vals))
        assert statistics.mean(t for t,d in vals if d)==b
        assert statistics.mean(t-(a+(m-1)*b-t)/(m-1) for t,d in vals)==0

def theory(t,law):
    m=len(t)
    if law=='drift':
        def term(i,j):
            u=t[i][0][1]/t[i][0][2]
            v=t[j][1][1]/t[j][1][2]
            return .16*((1-u)*(1-v)+u*v)
        return sum(term(i,i)-sum(term(i,j) for j in range(m) if j!=i)/(m-1) for i in range(m))
    return m*(.0735 if law in ('template','copy') else 0.)

def mean_sheet(data):
    return statistics.mean(sum(v)/sum(n) for v,n in (zip(*rows) for rows in data.values()))
def one(view,layout,law,j):
    r=random.Random(f'ordinal/20261221/{view}/{law}/{j}')
    obs,alt,expect=[defaultdict(list) for _ in range(3)]
    for row in layout:
        pairs=generate(row['pairs'],r,law)
        m=len(pairs)
        assert min(map(len,itertools.chain.from_iterable(pairs)))==row['L']
        if j==0:check(pairs,False)
        for dest,val in zip((obs,alt,expect),(*quick(pairs),theory(row['pairs'],law)),strict=True):
            dest[row['sheet']].append((val,m))
    a,b,e=map(mean_sheet,(obs,alt,expect))
    return [float(a),float(b),float(a-b),e]

def tests():
    for n in range(2,8):
        t=[([24+i,2*i,2*n-1],[34-i,2*i+1,2*n-1]) for i in range(n)]
        for law in laws:check(generate(t,random.Random('tiny'+law+str(n)),law),True)
        shared=[([i%4 for i in range(k[0])],[i%4 for i in range(l[0])]) for k,l in t]
        check(shared,True)
        assert quick(shared)==(n,n)
    # Only the two central indices contribute, with offsets still inside the margins.
    for i,j in itertools.product(range(10),range(11)):
        a=[1]*10;b=[2]*11
        a[i]=b[j]=3
        x,y=quick([(a,b),([4]*12,[5]*11)])
        assert y==0 and x==F((i in (4,5))*(2*(i==j)-(abs(i-j)==1)),4)
    assert mean_sheet({'a':[(4,4),(0,2)],'b':[(0,9)]})==1/3
    print('PASS all permutations sizes 2-7, fixed template, unequal lengths, boundaries, sheet weights')

def save(name,d):
    b=(json.dumps(d,sort_keys=True,indent=1)+'\n').encode()
    p=P/name
    if sys.argv[1]=='simulate' and not p.exists():
        tmp=p.with_suffix('.part')
        with tmp.open('xb') as f:f.write(b)
        tmp.rename(p)
    assert p.read_bytes()==b

def main():
    start=time.monotonic()
    info={}
    for w,rows in sorted(load().items()):
        out={}
        scores={}
        n=[len(a['pairs']) for a in rows]
        stats=[orders(x) for x in n]
        for law in laws:
            path=P/f'{w}-{law}.json'
            if path.exists():z=json.loads(path.read_bytes())
            else:
                assert sys.argv[1]=='simulate'
                z=[]
                for j in range(20):
                    assert time.monotonic()-start<180
                    z.append(one(w,rows,law,j))
            assert len(z)==20 and all(abs(a-b-c)<1e-12 for a,b,c,e in z)
            assert len({e for a,b,c,e in z})==1
            save(path.name,z)
            vals=[c for a,b,c,e in z]
            scores[law]=vals
            out[law]=dict(mean=statistics.mean(vals),sd=statistics.stdev(vals),lo=min(vals),hi=max(vals),
                          expected=z[0][3],positive=sum(c>0 for c in vals),zero=vals.count(0),
                          original=statistics.mean(a for a,b,c,e in z),other=statistics.mean(b for a,b,c,e in z))
            print(w,law,out[law],round(time.monotonic()-start,2),flush=True)
        for law in laws[:-1]:
            for tag,trans in [('signed',lambda x:x),('absolute',abs)]:
                vals=[trans(x)-trans(y) for x,y in itertools.product(scores['copy'],scores[law])]
                out[law][tag]=[sum(v>0 for v in vals),vals.count(0),sum(v<0 for v in vals)]
        info[w]=dict(control=out,orders=math.prod(x for x,y in stats),deranged=math.prod(y for x,y in stats),
                     change_each=math.prod(x-1 for x,y in stats),other_edges=sum(m*(m-1) for m in n))
    save('artificial.json',info)

if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['test'],['simulate'],['check'])
    if sys.argv[1]=='test':tests()
    else:main()
