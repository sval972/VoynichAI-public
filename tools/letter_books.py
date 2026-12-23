"""L. Invented rows only, with no real input adapters."""
import sys,random,math,json,statistics
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from letter_paths import placements,blocks
D=Path(__file__).resolve().parents[1]/'reports/letter_site'
def rng(b,i,tag):
    return random.Random(int(sha256(f'L-20261222/{b}/{i}/{tag}'.encode()).hexdigest(),16))
def draw(b,i,law,mechanism):
    n=[12,24,48][i%3]
    r=rng(b,i,'letters')
    x=[r.choice('abcd')]
    for _ in range(1,n):x.append(x[-1] if r.random()<.35 else r.choice('abcd'))
    if all(a!=z for a,z in zip(x,x[1:])):x[-1]=x[-2]
    if len(set(x))==1:x[0]='a' if x[0]!='a' else 'b'
    x=''.join(x)
    rs=rng(b,i,'spaces')
    states=[]
    for k in range(n-1):
        stay=rs.random()<.7;fresh=rs.random()<.22
        states.append(states[-1] if k and law=='cluster' and stay else fresh)
    cut={k+1 for k,v in enumerate(states) if v} or {rs.randrange(1,n)}
    candidates={'uniform':list(range(n)),
        'repeat':[j for j in range(n) if (j and x[j-1]==x[j]) or (j+1<n and x[j]==x[j+1])],
        'touch':[j for j in range(n) if j in cut or j+1 in cut],
        'two':[j for j in range(n-1) if x[j]!=x[j+1]]}[mechanism]
    p=candidates[int(rng(b,i,'delete').random()*len(candidates))]
    source=[j for j in range(n) if j!=p]
    y=[x[j] for j in source]
    if mechanism=='two':y[p]=x[p]
    truth={(v,j+1) for j,(u,v) in enumerate(zip(source,source[1:]))
           if v==u+1 and (y[j],y[j+1])==(x[u],x[v])}
    return (x,''.join(y),rng(b,i,'choose').random()),(truth,cut)
def locate(x,y,u):
    a=placements(x,y)
    n=len(y)
    return min(3,len(a)),{'first':blocks(n,a[0]),'last':blocks(n,a[-1]),
           'uniform':blocks(n,a[int(u*len(a))]),'invariant':set.intersection(*(blocks(n,p) for p in a))}
def score(pred,truth,cut,n):
    assert len(pred)==len({j for i,j in pred})<=n
    return (n,len(truth),len(pred),len(pred&truth),len(pred-truth),
            sum(i in cut for i,j in truth),sum(i in cut for i,j in truth&pred))
def ratios(t):
    n,truth,calls,ok,wrong,total,got=t
    return [ok/truth if truth else None,wrong/calls if calls else None,1-calls/n,
            got/total if total else None,wrong/n]
def tiny():
    for method in ['first','last','uniform','invariant']:
        A=[]
        for truth in [{(3,2)},{(1,1)}]:
            for u in [.25,.75]:
                _,p=locate('baac','bac',u)
                A.append(score(p[method],truth,{1,3},2))
        assert ratios(list(map(sum,zip(*A))))==([0,None,1,0,0] if method=='invariant' else [.5,.5,.5,.5,.25])
    for i in range(60):
        query,(truth,cut)=draw(99,i,'cluster','two')
        assert query[1] in {query[0][:k]+query[0][k+1:] for k in range(len(query[0]))}
    print('tiny passed')
def run():
    records=defaultdict(list)
    for book in range(40):
        for law in ('independent','cluster'):
            for mechanism in ('uniform','repeat','touch','two'):
                totals=defaultdict(list)
                for i in range(60):
                    query,key=draw(book,i,law,mechanism)
                    runbin,pred=locate(*query)
                    for method,p in pred.items():
                        r=score(p,*key,len(query[1])-1)
                        if mechanism!='two' and method=='invariant':assert r[4]==0
                        for k in ['all',str(runbin)]:totals['/'.join((law,mechanism,method,k))].append(r)
                for k,v in totals.items():records[k].append([book,*map(sum,zip(*v))])
    def show(A):
        def summary(x):
            good=[v for v in x if v is not None]
            return [len(good),statistics.mean(good) if good else None,
                    statistics.stdev(good)/math.sqrt(len(good)) if len(good)>1 else None]
        return [summary(y) for y in zip(*(ratios(v[1:]) for v in A))]
    return dict(books=records,stats={k:show(v) for k,v in records.items()})
if __name__=='__main__':
    if not __debug__:raise SystemExit
    tiny()
    mode,=sys.argv[1:]
    if mode=='save':
        path=D/'L.json'
        (D/'L_attempt').touch(exist_ok=False)
        t=run()
        with path.open('x',encoding='utf-8') as h:json.dump(t,h,sort_keys=True)
    elif mode=='read':
        t=json.loads((D/'L.json').read_bytes())
        for k,v in t['stats'].items():
            if k.endswith('/all'):print(k,[round(s[1]*100,2) if s[0] else None for s in v])
    else:assert mode=='test'
