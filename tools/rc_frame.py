"""Repeated middle divisions. Custody boundary before any ZL analysis."""
import sys,json,hashlib
from collections import Counter,defaultdict
from pathlib import Path
from itertools import combinations,accumulate
from dataclasses import dataclass,asdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import repeat_admit as prior
D=prior.s.ROOT/'reports/rc'
def load(name):return json.loads((D/(name+'.json')).read_bytes())
def save(name,z):
    with (D/(name+'.json')).open('x',newline='\n') as f:
        print(json.dumps(z,sort_keys=True,allow_nan=False,separators=(',',':')),file=f)
def verify(k):
    for p,h in load(k).items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
def project(raw,release=False):
    I=prior.index(raw)
    loss=Counter();rows=[];target=[]
    for k in sorted(I['IT'].keys()|I['ZL'].keys()):
        for w in ('IT','ZL'):
            loss[w+'/'+(I[w][k][2] if k in I[w] else 'absent')]+=1
        if any(k not in I[w] for w in I):loss['missing']+=1;continue
        r,x,j=I['IT'][k]
        t,z,b=I['ZL'][k]
        assert (r['folio_group'],x.sheet,x.label,r['locus_id'])==(t['folio_group'],z.sheet,z.label,t['locus_id'])
        if x.zone[0]!=z.zone[0]:loss['class']+=1;continue
        if j!='strict' or b not in ('strict','spacing'):loss['quality']+=1;continue
        stream=''.join(r['segments'])
        loss['before/'+b]+=1
        if stream!=''.join(t['segments']):loss['different/'+b]+=1;continue
        loss['after/'+b]+=1
        rows.append(dict(page=k[0],number=k[1],kind=x.zone[0],sheet=x.sheet,split=x.label,
                         ihl=list(x.zone[2:]),text=stream,cuts=list(accumulate(map(len,r['segments'])))[:-1]))
        if release:
            cuts=list(accumulate(map(len,t['segments'])))[:-1]
            mark={i:1 if m=='certain' else -1 for i,m in zip(cuts,t['boundaries'],strict=True)}
            check=t['text_without_comments']
            assert check.replace('.','').replace(',','')==stream
            d={};j=0
            for c in check:
                if c in '.,':d[j]=1 if c=='.' else -1
                else:j+=1
            assert d==mark
            target.append([b=='strict',[mark.get(i,0) for i in range(4,len(stream)-3)]])
    return (rows,loss,target) if release else (rows,loss)
def read(release=False):
    verify('admission')
    prior.pins()
    grants,_=prior.s.scope()
    assert Counter(grants.values())=={'train':47,'validation':27}
    return project(prior.par.src.read(),release)
@dataclass(frozen=True)
class Site:
    line:int
    i:int
    h:str
    s:str
    y:int
    mask:tuple
    ihl:tuple
    @property
    def q(self):return self.h.partition('-')[0]
def sites(rows):
    out=[]
    for k,r in enumerate(rows):
        t=r['text'];c=set(r['cuts'])
        for i in range(4,len(t)-3):
            out.append(Site(k,i,r['sheet'],t[i-4:i+4],int(i in c),
                   tuple(i+j in c for j in [-3,-2,-1,1,2,3]),tuple(r['ihl'])))
    return out
def pools(S):
    z=defaultdict(list)
    for j,x in enumerate(S):z[x.s].append(j)
    return dict(sorted(z.items()))
def edges(S,bag,A=None):
    z={}
    for s,ids in bag.items():
        a,b=[],[]
        for j in ids:
            v=A[j] if A!=None else S[j].y
            if v==1:a.append(j)
            if v==0:b.append(j)
        if a and b:
            pairs=[(i,j) for i in a for j in b if S[i].h!=S[j].h]
            if pairs:z[s]=pairs
    return z
def restrict(E,fn):
    out={s:[(i,j) for i,j in pairs if fn(i,j)] for s,pairs in E.items()}
    return {s:t for s,t in out.items() if t}
def independent(rows,S,E):
    lookup={(x.line,x.i):j for j,x in enumerate(S)}
    z=defaultdict(list)
    for k,r in enumerate(rows):
        t=r['text']
        for i,v in enumerate(zip(*(t[j:] for j in range(8)))):
            z[''.join(v)].append((k,i+4))
    test=set()
    for s,t in z.items():
        for (a,i),(b,j) in combinations(t,2):
            if rows[a]['sheet']==rows[b]['sheet']:continue
            l=i in rows[a]['cuts'];r=j in rows[b]['cuts']
            if l!=r:
                x,y=lookup[a,i],lookup[b,j]
                test.add((s,x if l else y,y if l else x))
    assert test=={(s,i,j) for s,L in E.items() for i,j in L}
    assert len(lookup)==sum(map(len,z.values()))==len(S)
def summary(rows):
    S=sites(rows);B=pools(S);E=edges(S,B)
    independent(rows,S,E)
    cross=[L for L in B.values() if len({S[j].h for j in L})>1]
    use=Counter(k for v in E.values() for e in v for k in e)
    ii=[S[j] for j in use]
    fn=lambda test:restrict(E,lambda i,j:test(S[i],S[j]))
    mask=fn(lambda a,b:a.mask==b.mask)
    checks=[len(S),len(B),len(cross),sum(map(len,cross)),len(E),sum(map(len,E.values())),
         sum(x.y for x in ii),sum(1-x.y for x in ii),len({x.line for x in ii}),len({x.h for x in ii}),
         len({x.q for x in ii}),len({s[3:5] for s in E}),len(fn(lambda a,b:a.q!=b.q)),
         len(fn(lambda a,b:'q20' not in (a.q,b.q))),len(mask),sum(map(len,mask.values())),
         len(fn(lambda a,b:a.ihl==b.ihl)),len(fn(lambda a,b:a.ihl==b.ihl and a.mask==b.mask))]
    byline=defaultdict(list)
    for x in ii:byline[x.line].append(x.i)
    print(checks)
    return dict(totals=checks,multiplicity=Counter(use.values()),pairs_per_string=Counter(map(len,E.values())),
            length=Counter(len(r['text']) for r in rows),incident_length=Counter(len(rows[x.line]['text']) for x in ii),
            overlap=Counter(abs(i-j) for v in byline.values() for i,j in combinations(v,2) if abs(i-j)<8),
            splits=Counter(rows[x.line]['split'] for x in ii),gatherings=Counter(x.q for x in ii),
            lines=Counter(map(len,byline.values())))
def census():
    rows,loss=read()
    assert len(rows)==1355 and loss['before/strict']+loss['before/spacing']==1932
    z=summary(rows)
    print(loss)
    assert z['totals']==[48683,31095,5213,22289,151,530,263,364,459,43,16,30,113,58,109,395,81,56]
    save('frame',rows);save('loss',loss);save('counts',z)
if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode and sys.argv[1:]==['count']):raise RuntimeError
    census()
