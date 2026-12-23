"""One-row lead. Forward eligibility and separate future-verification pass."""
import sys,json,hashlib
from collections import Counter,defaultdict
from pathlib import Path
from itertools import groupby
from dataclasses import dataclass,replace
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paragraph_distance as p, sheet_pair_input as s
OUT=s.ROOT/'reports/ahead'
V=('IT','ZL')
def load(name):
    return json.loads((OUT/(name+'.json')).read_bytes())
def put(name,data):
    OUT.mkdir(exist_ok=True)
    with (OUT/(name+'.json')).open('x',newline='\n') as f:
        print(json.dumps(data,allow_nan=False,ensure_ascii=True),file=f)
def verify(d):
    for path,digest in d.items():
        assert hashlib.sha256((s.ROOT/path).read_bytes()).hexdigest()==digest,path
def layout():
    files=json.loads((p.OUT/'binding.json').read_bytes())
    assert files['geometry.json']=='50728cc3e9d0be000e34b462faade78cc456d603fedb7c822e087083c1f9370c'
    verify({'tools/'+k:v for k,v in files.items() if k.endswith('.py') and (k.startswith('sheet_pair') or k in ('paragraph_distance.py','paragraph_distance_scope.py','check_development_groups_20261220.py'))})
    verify({'reports/paragraph_distance/geometry.json':files['geometry.json']})
    grants,design=s.scope()
    assert Counter(grants.values())==dict(train=47,validation=27)
    pin=p.src.saved('coverage',p.src.PIN)
    roster=p.src.saved('roster',pin['roster'])
    folds=p.src.folds(design)
    assert folds==roster['folds'] and design=={k:tuple(v) for k,v in roster['design'].items()}
    geo=json.loads((p.OUT/'geometry.json').read_bytes())
    assert set(geo)==set(V)
    views={w:sorted([p.Row(**(r|dict(zone=tuple(r['zone']),ids=tuple(r['ids'])))) for r in geo[w]],key=lambda r:(r.page,r.serial)) for w in V}
    exp=p.src.saved('exposure',pin['exposure'])
    mask={(x['w'],x['side'],int(x['address'].split('.')[1])):x for x in exp}
    assert len(mask)==len(exp)==sum(map(len,views.values()))
    for w,rows in views.items():
        assert len(set(x.key for x in rows))==len(set((x.page,x.serial) for x in rows))==len(rows)
        for x in rows:
            g,b,h,_=design[x.page]
            a=mask[w,*x.key]
            assert (x.view,x.sheet,x.label,x.zone[0],x.n,x.gap)==(w,h,b,a['kind'],a['slots'],0)
            assert (a['split'],a['sheet'],a['group'],a['fold'])==(grants[g],h,g,folds[h])
            assert x.ids==tuple(i for i in a['usable'] if 0<i<x.n-1)
    return views,{k:h for k,(_,_,_,h) in design.items()},folds
def words(views):
    rows,bank=p.project(p.src.read(),True)
    normalized=[]
    for _,it in groupby(sorted(rows,key=lambda x:(x.view,x.page,x.serial)),key=lambda x:(x.view,x.page)):
        last=None
        serial=0
        for x in it:
            serial+=1 if last is None or last+1==x.serial else 2
            last=x.serial
            normalized.append(replace(x,serial=serial,gap=0))
    assert normalized==views['IT']+views['ZL']
    return bank
def q(x):
    return x.sheet.split('-')[0] if x.view!='R' else x.sheet
def shape(w):
    return w[0],w[-1],len(w)
@dataclass(frozen=True)
class Case:
    row:p.Row
    k:int
    fold:int
    hand:str
    history:tuple
    @property
    def key(self):
        return self.row.key
    @property
    def cell(self):
        return self.row.page,self.row.zone,self.k
def forward(rows,hand,folds,loss=None):
    prev=None
    k=0
    lengths=[]
    for x in rows:
        join=p.status(prev,x) if prev else 'first'
        if join=='break':
            if k:
                lengths.append(k)
        elif join!='inside':
            lengths=[]
        k=1 if x.ok and x.opening else k+1 if join=='inside' and k else 0
        reason=('invalid' if not x.ok else 'unknown age' if not k else 'terminal' if x.end else
                'short' if len(x.ids)<2 else 'kept')
        if loss is not None:
            loss[reason]+=1
        if reason=='kept':
            yield Case(x,k,folds[x.sheet],hand[x.page],tuple(lengths))
        prev=x
def grades(rows,cases):
    use={c.key for c in cases}
    out={}
    for page,it in groupby(rows,key=lambda x:x.page):
        b=list(it)
        for i,x in enumerate(b):
            if x.key not in use: continue
            y=None
            for j in (0,1):
                if i+j+1>=len(b):
                    why=['missing Y','missing Z'][j]
                    break
                a=p.status(b[i+j],b[i+j+1])
                if a not in ('inside','break'):
                    why=['XY ','YZ '][j]+a
                    break
                if j==0: assert a=='inside'
                else:
                    y=int(a=='break')
                    why=str(y)
            out[x.key]=y,why
    assert len(out)==len(use)
    return out
def independent(rows):
    def ok(a,b):
        return (a.ok and b.ok and a.zone==b.zone and a.number==b.number-1 and
                a.serial==b.serial-1 and b.loc in ['*','+'] and a.end==b.opening)
    d={(x.page,x.serial):x for x in rows}
    out={}
    for x in rows:
        if not x.ok or x.end or len(x.ids)<2: continue
        a=x
        while not a.opening:
            prev=d.get((x.page,a.serial-1))
            if not prev or not ok(prev,a): break
            a=prev
        if a.opening:
            y,z=[d.get((x.page,x.serial+j)) for j in [1,2]]
            out[x.key]=(x.serial-a.serial+1,int(z.opening) if y and z and ok(x,y) and ok(y,z) else None)
    return out
def summarize(rows,hand,folds):
    lost=Counter()
    C=list(forward(rows,hand,folds,lost))
    G=grades(rows,C)
    assert independent(rows)=={c.key:(c.k,G[c.key][0]) for c in C}
    stats=defaultdict(lambda:defaultdict(Counter))
    hist=defaultdict(Counter)
    cells=defaultdict(Counter)
    uses=Counter()
    for c in C:
        x=c.row
        y,r=G[c.key]
        for k,v in dict(age=c.k,sheet=x.sheet,hand=c.hand,section=x.zone[2] if len(x.zone)>2 else None,
                        fold=c.fold,gathering=q(x),split=x.label).items():
            stats[k][str(v)][r]+=1
        if len(c.history)>=2:
            a=[t==c.k+1 for t in c.history]
            for h in ['two']+['mixed_all']*(len(set(a))>1)+['mixed_last2']*(a[-1]!=a[-2]):
                for j in ('all',x.sheet,q(x)):
                    hist[h,j]['prospective']+=1
                    hist[h,j]['graded']+=int(y is not None)
        if y is not None:
            cells[x.sheet,c.cell][y]+=1
            uses.update((x.page,x.number+j) for j in range(3))
    mix=[(h,v[0],v[1]) for (h,_),v in cells.items() if len(v)==2]
    ct=Counter(r for y,r in G.values())
    tab=[len(C),len(C)-ct['0']-ct['1'],ct['0']+ct['1'],ct['1'],len(set(h for h,_ in cells)),len(mix),
         sum(min(a,b) for h,a,b in mix),sum(a*b for h,a,b in mix),len(set(h for h,a,b in mix))]
    fit=[Counter(G[c.key][0] for c in C if c.fold!=i and G[c.key][0]!=None) for i in range(5)]
    return C,G,dict(totals=tab,loss=lost,reasons=ct,overlap=Counter(uses.values()),strata=stats,
                    history={h+':'+j:v for (h,j),v in hist.items()},fit=fit)
def census():
    v,h,f=layout()
    a={}
    gs=[]
    for w,t,m in [('IT',[1921,176,1745,345,45,132,241,1263,24],234),('ZL',[1779,198,1581,325,45,125,226,1181,23],230)]:
        c,g,z=summarize(v[w],h,f)
        print(w,z['totals'],z['reasons'],z['strata']['gathering']['q20']['1'])
        assert z['totals']==t and z['strata']['gathering']['q20']['1']==m and all(len(k)==2 for k in z['fit'])
        a[w]=z
        gs.append(g)
    l,r=gs
    a['common']=Counter(str(l[k][0])+'/'+str(r[k][0]) for k in l.keys()&r.keys())
    print(a['common'])
    put('roster',a)
def support(C,measurable,bank):
    out=[]
    for j in range(5):
        train=Counter(w for c in C if c.fold!=j and c.key in measurable for w in bank[c.row.view,c.key])
        n=Counter(map(shape,train))
        good={w for w in train if n[shape(w)]>1}
        test=[c for c in C if c.fold==j and c.key in measurable]
        match=[c for c in test if good.intersection(bank[c.row.view,c.key])]
        out.append(dict(fold=j,test=len(test),supported=len(match),sheets=len({c.row.sheet for c in match}),
                        movable=sum(train[w] for w in good),tokens=train.total(),fixed_shapes=sum(v==1 for v in n.values()),
                        types=len(train),hapax=sum(v==1 for v in train.values()),shapes=len(n)))
    return out
def lexical():
    verify(load('admission'))
    v,h,f=layout()
    bank=words(v)
    out={}
    for w in V:
        c,g,z=summarize(v[w],h,f)
        assert z['totals']==load('roster')[w]['totals']
        a=support(c,{k for k,(y,r) in g.items() if y!=None},bank)
        out[w]=dict(rows=sum(i['supported'] for i in a),sheets=sum(i['sheets'] for i in a),folds=a)
        print(w,out[w]['rows'],out[w]['sheets'])
    put('support',out)
if __name__=='__main__':
    assert sys.flags.isolated and sys.dont_write_bytecode
    if not __debug__: raise RuntimeError
    {'census':census,'support':lexical}[sys.argv[1]]()
