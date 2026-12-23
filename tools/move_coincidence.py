"""W. Exact uniform assignments to internal positions on invented rows."""
import sys,itertools,math,random,hashlib,json,statistics
from collections import Counter,defaultdict
from pathlib import Path
from functools import lru_cache
sys.path.insert(0,str(Path(__file__).resolve().parent))
from move_chain import D,binary,oracle,symbol
from length_wrap import interval
LAWS=['nested','noise','parent','edge','right','left']
def draw(r,law):
    t=[];moves=0
    for i in range(12):
        u=r.random()
        if law=='nested':a,b=u<.35,u<.23
        elif law=='noise':a,b=u+r.gauss(0,.17)<.30,u+r.gauss(0,.17)<.30
        elif law=='parent':a,b=r.random()<(.9 if u<.3 else .03),r.random()<(.65 if u<.3 else .12)
        elif law=='edge':
            p=.52 if i<3 or i>=9 else .09
            a,b=u<p,r.random()<p
        else:a=b=u<.3
        t.append(symbol(str(int(a)),str(int(b))))
    if law in ('left','right'):
        for i in range(0,12,2):
            x=i+int(law=='left');y=i+1-int(law=='left')
            if t[x]=='X' and t[y]=='.' and r.random()<.85:
                moves+=1;t[x]='A';t[y]='B'
    return ''.join(t),moves
def bands(t,fine):return [t[:3],t[3:-3],t[-3:]] if fine and len(t)>=6 else [t]
def key(t,fine):return tuple((''.join('X' if v=='X' else '.' for v in a),a.count('A'),a.count('B')) for a in bands(t,fine))
@lru_cache(None)
def lawdp(groups):
    # A first possible edge can always belong to a maximum: greedy count.
    states={('',0):1};total=1
    for mask,x,y in groups:
        n=mask.count('.');total*=math.comb(n,x)*math.comb(n-x,y)
        q={(x,y,last,h):v for (last,h),v in states.items()}
        for ch in mask:
            z=Counter()
            for (a,b,last,h),v in q.items():
                z[a,b,'',h]+=v
                if ch=='X':continue
                if a:z[a-1,b,'' if last=='B' else 'A',h+(last=='B')]+=v
                if b:z[a,b-1,'' if last=='A' else 'B',h+(last=='A')]+=v
            q=z
        states={(last,h):v for (a,b,last,h),v in q.items() if a==b==0}
    s=Counter()
    for (_,h),v in states.items():s[h]+=v
    assert sum(s.values())==total
    return dict(s)
@lru_cache(None)
def backward(groups):
    # Choose A positions in each band first, then B among remaining ones.
    # Collapse each band into counts of run extensions, right to left.
    base={('',0,0):1}
    for mask,x,y in reversed(groups):
        free=tuple(i for i,k in enumerate(mask) if k=='.')
        new=Counter()
        for A in itertools.combinations(free,x):
            for B in itertools.combinations([i for i in free if i not in A],y):
                chars=['A' if i in A else 'B' if i in B else '.' for i in reversed(range(len(mask)))]
                for (prev,n,count),weight in base.items():
                    last=prev;L=n;v=count
                    for t in chars:
                        if t=='.' or t==last:
                            v+=L//2;L=0
                        if t!='.':L+=1
                        last=t
                    new[last,L,v]+=weight
        base=new
    out=Counter()
    for (_,L,v),weight in base.items():out[v+L//2]+=weight
    return dict(out)
def convolve(A,B):
    z=Counter()
    for i,v in A.items():
        for j,w in B.items():z[i+j]+=v*w
    return dict(z)
def tail(polys,target):
    z={0:1}
    for p in polys:z=convolve(z,p)
    # Independent integer polynomial packing without carries.
    total=math.prod(sum(p.values()) for p in polys);bits=total.bit_length()
    product=math.prod(sum(v<<(k*bits) for k,v in p.items()) for p in reversed(polys))
    assert product==sum(v<<(k*bits) for k,v in z.items()) and target in z
    above=sum(v for k,v in z.items() if k>=target)
    assert above==total-sum((product>>(j*bits))% (1<<bits) for j in range(target))
    return dict(p=above/total,alert=20*above<=total,constant=len(z)==1,
                mean=sum(k*v for k,v in z.items())/total,tail=[above,total])
def check():
    for n in range(6):
        tally=defaultdict(Counter)
        for x in itertools.product('.XAB',repeat=n):
            t=''.join(x);tally[key(t,False)][oracle(t)[0][1]]+=1
        for g,H in tally.items():assert H==lawdp(g)==backward(g)
    # exhaustive variable strata
    tally=defaultdict(Counter)
    for x in itertools.product('.XAB',repeat=7):
        t=''.join(x);tally[key(t,True)][oracle(t)[0][1]]+=1
    for g,H in tally.items():assert H==lawdp(g)==backward(g)
def evaluate(phase,law,i):
    r=random.Random(int(hashlib.sha256(repr(('W-v1',phase,law,i)).encode()).hexdigest(),16))
    sheets=[];P=[[],[]];N=0
    for j in range(8):
        d=[draw(r,law) for _ in range(3)]
        stats=Counter()
        for t,moves in d:
            a,F=binary(t)
            assert a[1]==moves or law not in ('left','right')
            stats.update(dict(links=a[1],shift=moves,right=sum(v=='A' for _,v in F),left=sum(v=='B' for _,v in F),
                              ambiguous=a[5]>1))
        N+=stats['links']
        line=[]
        for b in (0,1):
            H=[key(t,b) for t,_ in d]
            polys=[lawdp(g) for g in H]
            assert polys==[backward(g) for g in H]
            P[b].extend(polys)
            line.append(tail(polys,stats['links']))
        sheets.append(dict(stats=stats,null=line))
    return dict(sheets=sheets,links=N,null=[tail(p,N) for p in P])
def summary(books):
    for name,D0 in books.items():
        print(name,'mean links, planted, forced right/left, ambiguous rows',*[statistics.mean(sum(z['stats'][k] for z in b['sheets']) for b in D0) for k in ['links','shift','right','left','ambiguous']])
        for j in range(2):
            x=[b['links']-b['null'][j]['mean'] for b in D0]
            sheet=[z['null'][j] for b in D0 for z in b['sheets']]
            calls=sum(b['null'][j]['alert'] for b in D0)
            print(j,round(statistics.mean(x),4),round(statistics.stdev(x)/math.sqrt(len(x)),4),calls,interval(calls,len(x)),sum(b['null'][j]['constant'] for b in D0),sum(z['alert'] for z in sheet),sum(z['constant'] for z in sheet),flush=True)
if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['practice']:
        check()
        for law in LAWS:evaluate('tune',law,0)
        print('practice passed')
    else:
        cmd=sys.argv[1];assert cmd in ('read','held')
        B={}
        for k in LAWS:
            p=D/('moves-'+k+'.jsonl')
            if cmd=='held':
                with p.open('x') as out:
                    for i in range(40):
                        out.write(json.dumps(evaluate('held',k,i))+'\n');out.flush()
            B[k]=[json.loads(t) for t in p.read_text().splitlines()]
            assert len(B[k])==40
        summary(B)
