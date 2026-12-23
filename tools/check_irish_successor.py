"""Alternative length signature index, occurrence products and independent grading."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
import hashlib,sys,json,math,re
from unicodedata import normalize
sys.path.insert(0,str(Path(__file__).resolve().parent))
import irish_successor as s
from check_irish_discovery import parse


def band(n):
    k=0
    while 2**(k+1)<=n:
        k+=1
    return k


def arrays(data):
    out=defaultdict(list)
    for i,j,w,v in data:
        out[w].append(v)
    return dict(out)


def alternate(rx,dx):
    bysize=Counter(map(len,dx))
    byend=Counter((len(w),w[-1]) for w in dx)
    byband=Counter((len(w),w[-1],band(len(x))) for w,x in dx.items())
    lookup=defaultdict(set)
    for d,n in dx.items():
        for i in range(len(d)-1):
            lookup[d[:i],d[i+1:],band(len(n))].add(d)
    raw={'L':{(r,r[1:]) for r in rx if r[1:] in dx},
         'S':{(d[1:],d) for d in dx if d[1:] in rx}}
    valid={}
    funnel={}
    for k,t in raw.items():
        counts=Counter()
        mult=Counter()
        for r,d in t:
            mult[r]+=1
            f=band(len(dx[d]))
            counts['length']+=bysize[len(d)]>=2
            counts['ending']+=byend[len(d),d[-1]]>=2
            counts['band']+=byband[len(d),d[-1],f]>=2
            words=set()
            for i in range(len(d)-1):
                words.update(lookup[d[:i],d[i+1:],f])
            words.discard(d)
            counts['substitution']+=bool(words)
            words.discard(r)
            counts['receiver_removed']+=bool(words)
            words={x for x in words if (x[1:]!=r if k=='S' else x!=r[1:])}
            counts['clean']+=bool(words)
            if words:
                valid[k,r,d]=tuple(sorted(words))
        n=sum(len(r)>(1 if k=='L' else 0) for r in rx)
        funnel[k]=dict(receiver_types=len(rx),length_ok=n,with_relative=len(mult),no_relative=n-len(mult),
                       raw_edges=len(t),raw_multiple=sum(z>1 for z in mult.values()),steps=dict(counts))
    return valid,funnel


def matches(x,y):
    return F(sum(a==b for a in x for b in y),len(x)*len(y))


def check(data):
    surf,links=s.surface(data)
    for d,r in s.DIRECTIONS:
        rx,dx=arrays(data[r]),arrays(data[d])
        index,funnel=alternate(rx,dx)
        z=links[d+r]
        assert { (v.way,v.r,v.d):v.cs for v in z}==index and len(z)==len(index)
        assert funnel==surf[d+r]['steps']
        for v in z:
            a,b=rx[v.r],dx[v.d]
            union=set().union(*(dx[c] for c in v.cs))
            assert v.alt==matches(a,b)
            assert v.control==sum(matches(a,dx[c]) for c in v.cs)/len(v.cs)
            assert v.outside==sum(x not in union and x not in b for x in a)
            assert v.overlap==len(set(b)&union)
        print('checked spelling edges',d+r,len(z),flush=True)
    return surf,links


def toybank():
    # xab has two possible longer donors for ab. A first-letter swap is a rival, never a control.
    rx={'ab':['often','rare'],'txab':['often'],'qa':['new'],'ax':['x'],'x':['y']}
    dx={'xab':['often','rare'],'yab':['rare','rare'],'xabx':['often'],
        'xbb':['often','often'],'ybb':['rare','other'],'xcb':['rare']*3,
        'zab':['rare']*4,'a':['x'],'x':['x'],'ax':['x'],'bx':['n']}
    return rx,dx


def invented():
    rx,dx=toybank()
    n=lambda v:{k:len(x) for k,x in v.items()}
    z,steps=s.choose(n(rx),n(dx))
    table={(k,r,d):v for k,r,d,v in z}
    assert table['S','ab','xab']==('xbb','xcb') and table['S','ab','yab']==('ybb',)
    assert len(table)==3 and len(table['L','txab','xab'])==3
    assert sum(r in ('qa','ax','x') for _,r,d in table)==0
    assert table==alternate(rx,dx)[0]
    changed={k:['never']*len(x) for k,x in rx.items()}
    assert alternate(changed,dx)==alternate(rx,dx) and s.choose(n(changed),n(dx))==(z,steps)
    bank=lambda x:{k:Counter(v) for k,v in x.items()}
    e=s.contrast(z,bank(changed),bank(dx))
    assert all(x.alt==x.control==0 and x.outside==x.nr for x in e)
    assert s.result(e)['multiple']==1
    edge=next(x for x in s.contrast(z,bank(rx),bank(dx)) if x.way=='L')
    assert edge.control==F(1,3) and edge.alt==F(1,2)
    # Frequent successors can dominate with no discrimination.
    p=['usual']*9+['rare']
    assert matches(p,p)==F(82,100)
    assert matches(['usual'],['usual'])-matches(['usual'],['other'])==1
    assert matches(['usual'],['other'])-matches(['usual'],['usual'])==-1
    q=['usual']*99+['rare']
    assert matches(p,q)-matches(p,p)==F(72,1000)
    gain=sum(math.log2((q.count(x)/100)/(p.count(x)/10)) for x in p)/10
    assert gain<0 and 99**9*1*10**10<9**9*1*100**10
    print('collision reversal',gain)
    tagged=s.dictionary(dict(enumerate([('u','v',''),('u','w',''),('u','_',''),('t','v',''),
                                        ('q','v',''),('z','_',''),('a','v',''),('a','a','')])))
    for t,l in [('u','both'),('t','same'),('z','missing'),('a','ambiguous')]:
        assert s.classification(tagged[t],tagged['q'])==l
    def item(i,y):
        return s.Edge('L','p'+i,i,('t',),1,1,F(y),F(0),False,0,0)
    v=[(item('xx',1),'same'),(item('zz',0),'different'),(item('yy',0),'different'),
       (item('xxa',0),'same'),(item('zza',1),'different')]
    base,_=s.comparison(v)
    assert base['gap']==0 and base['raw_gap']==F(1,6)
    assert s.comparison(v[1:])[0]['gap']==-1 and s.comparison([])[0]['gap'] is None
    def create(bank):
        return [(idx,j,x,y) for idx,(x,words) in enumerate(bank.items()) for j,y in enumerate(words)]
    out,links=check({'A':create(rx),'N':create(dx)})
    tags={p:{j:(x,x,'_') for j,x in enumerate(bank)} for p,bank in [('A',rx),('N',dx)]}
    tags['A'][0]=('ab','xab','_')
    saved=s.annotate(links,tags)
    assert saved['NA']['S']['status']=={'same':1,'different':1}
    assert saved['NA']['S']['full']['mixed']==0 and not saved['NA']['S']['support']
    assert saved['NA']['L']['status']=={'different':1}
    assert not s.assess([],{},{} )['positive']
    # Every small two-count assignment, independent filtering by signatures.
    for j in range(256):
        d={x:([1,1] if j>>i&1 else [1]) for i,x in enumerate(['x','ab','xab','yab','xbb','xay','xxb','my'])}
        offers,steps=s.choose(n(rx),n(d))
        assert {(k,r,a):cs for k,r,a,cs in offers}==alternate(rx,d)[0]
    print('synthetic controls and support passed')


def dictionary(raw):
    tables={p:defaultdict(set) for p in 'AN'}
    for block in raw.decode().strip().split('\n\n'):
        first,_,*lines=block.splitlines()
        p='N' if int(first.split()[-1])<2925 else 'A'
        for line in lines:
            f=line.split('\t')
            if not re.fullmatch(r'(?:_|SpaceAfter=No|NamedEntity=[^|]+)(?:\|(?:SpaceAfter=No|NamedEntity=[^|]+))*',f[9]):
                continue
            a,l=[normalize('NFC',x.lower()) for x in f[1:3]]
            if a.isalpha():
                tables[p][a].add(l)
    return tables


def label(a,b):
    bad=any(len(u-{'_',''})>1 for u in [a,b])
    miss=bool((a|b)&{'_',''})
    if bad or miss:
        return 'both' if bad and miss else 'ambiguous' if bad else 'missing'
    return 'same' if a==b else 'different'


def audit_grade(raw,links):
    tables=dictionary(raw)
    obj=json.loads((s.OUT/'lemma.json').read_bytes())
    for d,r in s.DIRECTIONS:
        for way in ['L','S','LS']:
            z=obj[d+r][way]
            valid=defaultdict(list)
            stats=Counter()
            controls=Counter()
            for e in links[d+r]:
                if e.way not in way:
                    continue
                lab=label(tables[r][e.r],tables[d][e.d])
                stats[lab]+=1
                controls.update(label(tables[r][e.r],tables[d][c]) for c in e.cs)
                if lab not in ('same','different'):
                    continue
                a,b=sorted((e.r,e.d),key=len)
                valid[a].append(((len(e.r)>len(e.d),b[0],len(a),band(e.nr),band(e.nd)),lab=='same',e.diff))
            assert z['status']==stats and z['control']==controls
            def compute(drop):
                rows=[(x,k,v,u) for x in valid if x!=drop for k,v,u in valid[x]]
                mixed=set(k for x,k,v,u in rows if v)&set(k for x,k,v,u in rows if not v)
                def mean(vals):
                    return sum(vals,F(0))/len(vals) if vals else None
                out={'mixed':len(mixed)}
                for v,name in [(True,'same'),(False,'different')]:
                    subset=[(x,k,u) for x,k,y,u in rows if y==v]
                    out['raw_'+name]=mean([u for _,_,u in subset])
                    out[name+'_short']=len({x for x,k,u in subset if k in mixed})
                    out[name]=mean([mean([u for _,j,u in subset if j==k]) for k in mixed])
                for a in ('','raw_'):
                    x,y=out[a+'same'],out[a+'different']
                    out[a+'gap']=None if None in (x,y) else x-y
                return out
            top=compute(None)
            for k,y in top.items():
                assert s.num(y)==z['full'][k]
            results=[compute(x) for x in valid]
            for k,o in z['deletions'].items():
                v=[a[k] for a in results if a[k]!=None]
                assert o['undefined']==len(results)-len(v)
                if v:
                    assert (o['min'],o['max'])==(s.num(min(v)),s.num(max(v)))
            print('checked classes and omissions',d+r,way,flush=True)


if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['invented']:
        invented()
    else:
        raw=s.m.TRAIN.read_bytes()
        assert hashlib.sha256(raw).hexdigest()==s.m.DIGEST
        surface,links=check(parse(raw)[0])
        assert s.encode(surface)==(s.OUT/'surface.json').read_bytes()
        if sys.argv[1:]==['lemma']:
            audit_grade(raw,links)
        else:
            assert sys.argv[1:]==['surface']
