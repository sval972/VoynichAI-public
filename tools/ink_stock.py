"""Stage I. Reconstruct the IT-only selection. Never project raw rows or a ZL column."""
import sys,json,hashlib,itertools,re
from collections import Counter,defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_input as s
D=s.ROOT/'reports/ink_stock'
pins={'frame':'6fcac30c14e6eb819d689bddb7ef55f62ffdeff3','counts':'2bd904f44c4101cce4f06e9e8b30b61cb25fd3b7',
      'loss':'f5c625c292357b577834a196f82c600e2166e376'}
def safe():
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode and Path.cwd().resolve()==s.ROOT):raise RuntimeError
def admit(name):
    p=s.ROOT/'reports/rc'/(name+'.json')
    assert name in pins and p==p.resolve()
    b=p.read_bytes()
    if s.roster.oid(b)!=pins[name]:raise RuntimeError('wrong intake binding')
    return json.loads(b,object_pairs_hook=s.roster.unique)
def encode(z):return (json.dumps(z,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n').encode()
def save(k,z):
    D.mkdir(exist_ok=True)
    assert D.resolve()==D
    with (D/(k+'.json')).open('xb') as f:f.write(encode(z))
def get(k):return json.loads((D/(k+'.json')).read_bytes(),object_pairs_hook=s.roster.unique)
def index(rows,d,g):
    seen=set();U={};B=defaultdict(lambda:[[],[]]);sheets={}
    for r in rows:
        assert set(r)==set('page number kind sheet split ihl text cuts'.split())
        p,n,k,h,l,c,t=map(r.get,'page number kind sheet split cuts text'.split())
        assert p in d and d[p][0] in g and l==g[d[p][0]]==d[p][1] and h==d[p][2]
        assert k in ('P0','P1') and type(n)==int and n>0 and (p,n) not in seen
        seen.add((p,n))
        assert re.fullmatch('[abcdefghijklmnopqrstuvxyz]+',t) and c==sorted(set(c)) and all(type(x)==int and 0<x<len(t) for x in c)
        for i in range(4,len(t)-3):
            a=p,n,k,i
            U[a]=(h,l,int(i in c),[int(j in c) for j in range(i-3,i+4)],len(t),d[p][0])
            B[t[i-4:i+4]][int(i in c)].append(a)
    E=sorted((min(i,j),max(i,j)) for X,Y in B.values() for i in X for j in Y if U[i][0]!=U[j][0])
    incident={v for e in E for v in e}
    ids={a:'s%03d'%i for i,a in enumerate(sorted(incident),1)}
    lines={a:'l%03d'%i for i,a in enumerate(sorted({v[:3] for v in incident}),1)}
    types={}
    for i,a in enumerate(sorted(min(X+Y) for X,Y in B.values() if X and Y and any(z in incident for z in X+Y)),1):
        types[a]='t%03d'%i
    K={a:types[min(X+Y)] for X,Y in B.values() if min(X+Y) in types for a in X+Y if a in incident}
    R={};S={};P={}
    for a,v in ids.items():
        h,l,y,m,n,group=U[a];q=h.split('-')[0]
        z=lines[a[:3]]
        R[z]=dict(page=a[0],number=a[1],kind=a[2],group=group,split=l,sheet=h,gathering=q,letters=n,it_strict=True,zl_strict=None,
                  simple=bool(re.fullmatch(r'f[1-9][0-9]*[rv]',a[0])))
        S[v]=dict(line=z,offset=a[3],type=K[a],cuts=m)
    for j,(a,b) in enumerate(E,1):
        assert K[a]==K[b] and U[a][2]!=U[b][2]
        P['p%03d'%j]=[ids[a],ids[b]]
    return dict(lines=R,sites=S,pairs=P)
def build():
    g,d=s.scope();assert Counter(g.values())==dict(train=47,validation=27)
    rows=admit('frame');loss=admit('loss');ref=admit('counts')
    assert len(rows)==1355 and (loss['after/strict'],loss['after/spacing'])==(784,571)
    T=index(rows,d,g);S=T['sites'];R=T['lines'];P=T['pairs']
    assert [len(set(v['type'] for v in S.values())),len(P),sum(v['cuts'][3] for v in S.values()),sum(1-v['cuts'][3] for v in S.values()),len(R),len({v['sheet'] for v in R.values()}),len({v['gathering'] for v in R.values()})]==ref['totals'][4:11]==[151,530,263,364,459,43,16]
    assert Counter(R[v['line']]['split'] for v in S.values())==ref['splits']
    assert Counter(R[v['line']]['gathering'] for v in S.values())==ref['gatherings']
    return T
def test():
    g={'g':'train'};d={p:('g','train','q1-'+p,1) for p in 'ab'}
    A=[dict(page=p,number=1,kind='P1',sheet=d[p][2],split='train',ihl=[],text='abcdefgh',cuts=[4] if p=='a' else []) for p in d]
    assert index(A,d,g)==index(A[::-1],d,g) and len(index(A,d,g)['pairs'])==1
    assert not index([A[0],dict(A[1],text='abcdefghx',cuts=[4])],d,g)['pairs']
    for z in [A[0],dict(A[1],page='unapproved'),dict(A[1],cuts=[2,2]),dict(A[1],split='validation'),dict(A[1],sheet='q9'),dict(A[1],target=1)]:
        try:index([A[0],z],d,g)
        except AssertionError:continue
        raise AssertionError
if __name__=='__main__':
    safe();test()
    if sys.argv[1:]==['build']:
        z=build();save('ledger',z);print({k:len(v) for k,v in z.items()})
    else:assert sys.argv[1:]==['test']
