"""Read only pinned public rank certificates. No spelling data. No identifier output."""
from collections import Counter,deque
from fractions import Fraction
from hashlib import sha1,sha256
from itertools import product
from pathlib import Path
import gzip,json,subprocess,sys,time

ROOT = Path(__file__).resolve().parents[1]
REV = '11f8391890195f088d9cd8879b25c6fcd16397a8'
BLOBS = {'IT_EVA.json.gz':'0d2fabfa3705760079b1a0160d9c2ff2b932dba4',
         'ZL_EVA.json.gz':'0ebede989a0924cb18f97ba94dc91d06c57370e9',
         'summary.json':'c8e4e5bc0881551235d2c7768e295342f27ecb38'}
PANELS = ('ALL','EQUAL','UNEQUAL')
OLD = {'IT_EVA':[(1460,457,326,24,45,213),(1057,270,182,19,44,162),(403,153,44,6,44,82)],
       'ZL_EVA':[(648,170,105,13,43,149),(490,104,55,10,43,96),(158,62,0,0,33,0)]}
KS = (20,22,24,25,26,30,32)


def blob(name):
    oid = BLOBS[name]
    def git(*args):
        return subprocess.check_output(['git','--no-replace-objects',*args],cwd=ROOT,stderr=subprocess.DEVNULL)
    for role in ('auditor','producer'):
        assert git('rev-parse',REV+':results/E2289/'+role+'_'+name).decode().strip()==oid
    b = git('cat-file','blob',oid)
    assert len(b)<100000 and sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==oid
    if name.endswith('.gz'):
        b = gzip.decompress(b)
    else:
        assert sha256(b).hexdigest()=='1c18b9f0e5082a6738755f0efd8df520558f51ab4ac7c075caf15a8525c6afd8'
    assert len(b)<2000000
    v = json.loads(b)
    assert json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()==b
    return v


def packets(block,key=None):
    assert set(block)=={'n','floor','packets'}
    rows,sets = [],[]
    for a,b,ids in block['packets']:
        assert type(a)==type(b)==int and 1<=a<=63 and a<=b<=min(a+26,len(ids))
        assert all(len(i)==3 and (key is None or i[0]==key) for i in ids)
        s = {tuple(i) for i in ids}
        assert len(s)==len(ids)
        rows.append((a,b,len(s)))
        sets.append(s)
    assert sum(c for _,_,c in rows)==block['n']>0
    assert sum(b-a for a,b,_ in rows)==block['floor']
    return rows,sets


def strip(v,summary,old):
    assert set(v)=={'pooled','local','omissions'} and set(v['local'])==set(v['omissions'])
    n,global_old,local_old,h,g,loo = old
    pooled,P = packets(v['pooled'])
    groups,L = [],[]
    for key,block in v['local'].items():
        rows,sets = packets(block,key)
        groups.append(rows)
        L.extend(sets)
        assert v['omissions'][key]==(local_old-block['floor'])/(n-block['n'])
    for partition in (P,L):
        assert sum(map(len,partition))==len(set().union(*partition))==n
    assert set().union(*P)==set().union(*L)
    assert len(groups)==g and max(v['pooled']['floor'],local_old)==global_old
    assert sum(d['floor'] for d in v['local'].values())==local_old
    assert sum(d['floor']>0 for d in v['local'].values())==h
    low=min(v['omissions'].values())
    assert round(low*1000)==loo
    assert summary==dict(lines=n,groups=g,affected=h,local_floor=local_old,local_fraction=local_old/n,
                         minimum_leave_group=low,pooled_floor=global_old,
                         decision='LOCAL_FLOOR' if n>=100 and h>=8 and low>.05 and local_old/n>.05 else 'UNRESOLVED')
    # Conflict edges between packet slots alone, no row labels or intersection sizes.
    conflict = [(i,j) for i,p in enumerate(P) for j,l in enumerate(L) if not p.isdisjoint(l)]
    return n,pooled,groups,conflict


def pack(A,B,edges):
    """Maximum sum of pairwise disjoint packet weights. Verify primal and dual."""
    m = len(A)
    weights = A+B
    s,t = len(weights),len(weights)+1
    residual = [Counter() for _ in range(t+1)]
    for i,w in enumerate(A):
        residual[s][i] = w
    for j,w in enumerate(B):
        residual[m+j][t] = w
    for i,j in edges:
        residual[i][m+j] = sum(weights)+1
    while True:
        prev = {s:None}
        Q = deque([s])
        while Q and t not in prev:
            u = Q.popleft()
            for v,z in residual[u].items():
                if z and v not in prev:
                    prev[v]=u
                    Q.append(v)
        if t not in prev:
            break
        path = []
        v = t
        while v!=s:
            path.append((prev[v],v))
            v = prev[v]
        amount = min(residual[u][v] for u,v in path)
        for u,v in path:
            residual[u][v]-=amount
            residual[v][u]+=amount
    keep = {i for i in range(t-1) if (i in prev)==(i<m)}
    trade = {(i,j):residual[m+j][i] for i,j in edges}
    # Each edge's assigned weight must be sacrificed at one or both ends.
    loads = Counter()
    for (i,j),z in trade.items():
        assert z>=0 and not (i in keep and m+j in keep)
        loads[i]+=z
        loads[m+j]+=z
    assert all(loads[i]<=w for i,w in enumerate(weights))
    value = sum(weights[i] for i in keep)
    assert value==sum(weights)-sum(trade.values())>=max(sum(A),sum(B))
    return value,keep


def cost(rows,k):
    return [max(0,b-1-k) for _,b,_ in rows]


def histogram(rows,k):
    freq = Counter(b for _,b,_ in rows)
    return sum(
        sum(f for r,f in freq.items() if r>j) for j in range(k+1,max(freq,default=0)))


def totals(n,P,G,edges):
    L = [row for group in G for row in group]
    sizes = [sum(c for _,_,c in g) for g in G]
    grid = []
    for k in range(89):
        local = [sum(cost(g,k)) for g in G]
        assert local==[histogram(g,k) for g in G]
        A,B = cost(P,k),cost(L,k)
        global_floor,keep = pack(A,B,edges)
        assert global_floor==histogram([r for i,r in enumerate(P+L) if i in keep],k)
        assert sum(A)==histogram(P,k) and sum(B)==sum(local)
        ds = [(sum(local)-e,n-c) for e,c in zip(local,sizes)]
        lo = min(ds,key=lambda a:(Fraction(*a),a))
        assert Fraction(*lo)==min(Fraction(histogram([r for i,g in enumerate(G) if i!=j for r in g],k),
                                              sum(c for i,c in enumerate(sizes) if i!=j)) for j in range(len(G)))
        grid.append((global_floor,sum(local),sum(z>0 for z in local),lo,sum(A)))
    assert grid[-1][:2]==(0,0) and all(all(x[i]>=y[i] for i in (0,1)) for x,y in zip(grid,grid[1:]))
    minima = [[next(k for k,r in enumerate(grid) if r[i]<=n*p//100) for p in (0,1,5,10)] for i in (0,1)]
    assert minima[0][0]==max(r[1]-1 for r in P+L) and minima[1][0]==max(r[1]-1 for r in L)
    return [n,len(G),minima,[grid[k] for k in KS]]


def tests():
    def rank(a):
        span = {0}
        for x in a:
            span |= {x^v for v in span}
        return len(span).bit_length()-1
    # K=1, F erases, E retains. Direct input cannot determine output.
    assert rank([1,1])==1 and rank([1,3])==2
    # Parity cannot see two extra equal signs. Two offsets violate a single constant.
    assert rank([1,1+2*(2%2)])==1 and rank([1,5])==2 and rank([1])==rank([5])==1
    for a,b,o in product(range(8),repeat=3):
        for flips in product((0,1),repeat=4):
            Z=[(o^(a if i&1 else 0)^(b if i&2 else 0)) for i in range(4)]
            rows=[1+2*(z^(4*e)) for z,e in zip(Z,flips)]
            assert rank(rows)<=3+sum(flips)
    assert rank([1,3,5,15])==4
    assert pack([4],[4],[(0,0)])[0]==4
    for mask in range(16):
        edges=[(i,j) for i,j in product(range(2),repeat=2) if mask>>(2*i+j)&1]
        for w in product(range(3),repeat=4):
            best=max(sum(v*u for v,u in zip(w,x)) for x in product((0,1),repeat=4)
                     if all(not (x[i] and x[2+j]) for i,j in edges))
            assert pack(w[:2],w[2:],edges)[0]==best
    assert totals(5,[(2,3,3),(1,2,2)],[[(2,3,3)],[(1,2,2)]],[(0,0),(1,1)])[2][0][0]==2
    print('invented checks passed')


def run():
    out = ROOT/'reports'/'SHARED_PARITY_COUNTS.json'
    with out.open('xb') as f:
        start=time.process_time()
        summary=blob('summary.json')
        assert set(summary)==set(OLD)
        released={}
        for view in OLD:
            data=blob(view+'.json.gz')
            assert set(data)==set(summary[view])==set(PANELS)
            stripped=[strip(data.pop(p),summary[view][p],old) for p,old in zip(PANELS,OLD[view])]
            assert not data
            for p,rows in zip(PANELS,stripped):
                released[view+' '+p]=totals(*rows)
                assert time.process_time()-start<30
        b=json.dumps(released,sort_keys=True,separators=(',',':')).encode()+b'\n'
        assert len(b)<20000
        f.write(b)
    print('verified aggregates only')


if __name__=='__main__':
    try:
        if not __debug__ or not sys.flags.isolated or not sys.dont_write_bytecode:
            raise ValueError
        if sys.argv[1:]==['invented']:
            tests()
        elif sys.argv[1:]==['aggregate']:
            run()
        else:
            raise ValueError
    except BaseException:
        print('HOLD: verification incomplete')
        raise SystemExit(1) from None
