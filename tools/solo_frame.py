"""Admission scaffold and limited projections. No assigned slot in a stored single bag."""
import sys,json,hashlib,collections as co
from pathlib import Path
from dataclasses import dataclass,asdict,replace
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_layouts as lay,sheet_pair_input as src,sheet_pair_coverage as cov
D=src.ROOT/'reports/solo'
V=('IT','ZL')
def verify(pins):
    for f,k in pins.items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==k,f
def save(name,t):
    D.mkdir(exist_ok=True)
    with (D/(name+'.json')).open('x',encoding='utf8',newline='\n') as f:
        print(json.dumps(t,sort_keys=True,ensure_ascii=True,separators=(',',':'),allow_nan=False),file=f)
def load(name):return json.loads((D/(name+'.json')).read_bytes())
def shape(w):return w[0],w[-1],len(w)
def q(h):return h.split('-')[0]
@dataclass(frozen=True,order=True)
class Double:
    page:str
    number:int
    kind:str
    n:int
    slots:tuple
    pair:tuple
    sheet:str
    fold:int
    label:str
    rule:str
    hand:str
    section:str
    @property
    def row(self):return self.page,self.number,self.kind
    @property
    def event(self):return self.row,self.n,self.slots,self.pair
@dataclass(frozen=True,order=True)
class Bag:
    page:str
    n:int
    form:tuple
    sheet:str
    fold:int
    slots:tuple
    labels:tuple
def key(b):return b.page,b.n,b.form
def num(r):
    p,j=r.loc.split('.')
    assert p==r.page and j.isdigit()
    return int(j)
def group(r):
    buckets=co.defaultdict(list)
    for j,w in enumerate(r.slots):
        if w and 0<j<len(r.slots)-1:buckets[shape(w)].append((j,w))
    return buckets
def double(r,t):
    return Double(r.page,num(r),r.kind,len(r.slots),tuple(i for i,w in t),tuple(sorted(w for i,w in t)),
                  r.sheet,r.fold,r.split,r.rule,str(r.hand),str(r.section))
def single_key(r,s):return r.page,len(r.slots),s,r.sheet,r.fold
def blind(rows):
    slots=co.defaultdict(list);labels=co.defaultdict(list)
    doubles=[];loss=co.Counter();addresses={};owner={};folds={}
    for r in rows:
        assert r.kind in ('P0','P1') and (r.page,num(r)) not in addresses
        assert owner.setdefault(r.page,(r.sheet,r.split))==(r.sheet,r.split)
        assert folds.setdefault(r.sheet,r.fold)==r.fold
        addresses[r.page,num(r)]=[r.kind,r.sheet]
        buckets=group(r)
        loss['lines']+=1
        loss['rule/'+r.rule]+=1
        loss['interior_holes']+=sum(w is None for w in r.slots[1:-1])
        loss['empty']+=not buckets
        line=False
        for s,t in buckets.items():
            if len(t)==1:
                k=single_key(r,s)
                slots[k].append(t[0][0]);labels[k].append(t[0][1])
            elif len(t)==2 and t[0][1]!=t[1][1]:
                doubles.append(double(r,t));line=True
            else:loss['same' if len(t)==2 else 'three_plus']+=1
        loss['no_double']+=not line
    bags=[Bag(*k,tuple(sorted(slots[k])),tuple(sorted(labels[k]))) for k in sorted(slots)]
    return bags,sorted(doubles),sorted([p,j,*v] for (p,j),v in addresses.items()),loss
def audit(rows,bags,doubles):
    tables=co.defaultdict(lambda:[[],[]])
    d=[]
    for r in reversed(rows):
        t={i:w for i,w in enumerate(r.slots[1:-1],1) if w!=None}
        for i,x in t.items():
            same=[j for j,y in t.items() if len(x)==len(y) and x[0]==y[0] and x[-1]==y[-1]]
            if len(same)==1:
                a,b=tables[(r.page,len(r.slots),(x[0],x[-1],len(x)),r.sheet,r.fold)]
                a.append(i);b.append(x)
            if len(same)==2 and i==min(same) and x!=t[max(same)]:
                d.append(((r.page,int(r.loc.split('.')[1]),r.kind),len(r.slots),tuple(same),tuple(sorted([x,t[max(same)]]))))
    assert sorted(d)==sorted(x.event for x in doubles)
    assert tables.keys()=={(*key(b),b.sheet,b.fold) for b in bags}
    for b in bags:
        i,l=tables[*key(b),b.sheet,b.fold]
        assert sorted(i)==list(b.slots) and sorted(l)==list(b.labels)
def sources(B,d):
    return [i for i,b in enumerate(B) if b.fold!=d.fold and d.pair[0] in b.labels and d.pair[1] in b.labels]
def summarize(B,E):
    where=co.defaultdict(set)
    for i,b in enumerate(B):
        for w in b.labels:where[w].add(i)
    stats=co.Counter();valid=[];multiplicity=co.Counter();widths=co.Counter()
    for d in E:
        a,b=[{i for i in where[w] if B[i].fold!=d.fold} for w in d.pair]
        stats['both']+=bool(a and b)
        stats['missing_both']+=not(a or b)
        stats['missing_one']+=bool(a)!=bool(b)
        stats['page']+=bool({B[i].page for i in a}&{B[i].page for i in b})
        support=a&b
        assert support==set(sources(B,d))
        if support:
            valid.append(d)
            multiplicity[len(set(B[i].sheet for i in support))]+=1
            widths[len(support)]+=1
            stats['forced_tie']+=all(len(set(B[i].slots))==1 for i in support)
            stats['forced_cells']+=sum(len(set(B[i].slots))==1 for i in support)
            stats['offers']+=sum(B[i].labels.count(d.pair[0])*B[i].labels.count(d.pair[1]) for i in support)
    counts=[sum(len(b.slots) for b in B),len(E),len(valid),len({d.row for d in valid}),
          len({d.sheet for d in valid}),len({q(d.sheet) for d in valid}),len({d.pair for d in valid}),
          len({shape(d.pair[0]) for d in valid}),sum(q(d.sheet)=='q20' for d in valid)]
    def freq(fn):return co.Counter(co.Counter(map(fn,valid)).values())
    return valid,dict(counts=counts,funnel=stats,sources=multiplicity,cells=widths,pair_freq=freq(lambda d:d.pair),
                      shape_freq=freq(lambda d:shape(d.pair[0])),strata={k:co.Counter(getattr(d,k) for d in valid)
                      for k in ('label','hand','section','sheet','rule','fold')})
def read():
    grants,design=src.scope()
    assert co.Counter(grants.values())==dict(train=47,validation=27)
    meta=lay.read('coverage',lay.PIN)
    ro=lay.read('roster',meta['roster'])
    assert {k:tuple(v) for k,v in ro['design'].items()}==design and ro['folds']==cov.folds(design)
    design2,raw=src.read()
    rows,exp=cov.project(raw,ro['folds'])
    assert design2==design and exp==lay.read('exposure',meta['exposure'])
    assert len(rows)==len({(r.w,r.page,num(r)) for r in rows})
    return rows,raw
def decode(w):
    t=load('scaffold')[w]
    return ([Bag(**(b|dict(form=tuple(b['form']),labels=tuple(b['labels']),slots=tuple(b['slots'])))) for b in t['B']],
            [Double(**(x|dict(slots=tuple(x['slots']),pair=tuple(x['pair'])))) for x in t['D']],t['A'])
def match(z):
    u,v=z
    assert len(u)==len(v)==2
    m,n=[{(p,i):(k,h) for p,i,k,h in A} for E,A in z]
    assert all(m[k][1]==n[k][1] for k in m.keys()&n.keys())
    return dict(joint=len(m.keys()&n.keys()),conflict=sum(m[k]!=n[k] for k in m.keys()&n.keys()),
                one=len(m.keys()^n.keys()),both_rows=len({d.row for d in u[0]}&{d.row for d in v[0]}),
                exact=len({d.event for d in u[0]}&{d.event for d in v[0]}))
def census():
    verify(load('admission'))
    rows,raw=read()
    uncertain={(r['source_id'],r['locus_id']):{shape(w) for i,w in enumerate(r['segments'])
        if 0<i<len(r['segments'])-1 and src.PLAIN.fullmatch(w) and 'uncertain' in r['boundaries'][i-1:i+1]}
        for r,h,hand in raw}
    store={};result={};common=[]
    for w in V:
        t=[r for r in rows if r.w==w]
        B,E,A,loss=blind(t)
        audit(t,B,E)
        assert blind(t[::-1])==(B,E,A,loss)
        keep,info=summarize(B,E)
        strict=[r for r in t if r.rule=='strict']
        b,e,_,_=blind(strict)
        audit(strict,b,e)
        _,st=summarize(b,e)
        _,red=summarize([x for x in B if q(x.sheet)!='q20'],[x for x in E if q(x.sheet)!='q20'])
        def hazard(L):
            return sum(shape(d.pair[0]) in uncertain[w,d.page+'.'+str(d.number)] for d in L)
        result[w]=dict(all=info,strict=st,reduced=red,loss=loss,uncertain_segments=[hazard(E),hazard(keep)])
        common.append((keep,A))
        store[w]=dict(B=list(map(asdict,B)),D=list(map(asdict,E)),A=A)
        print(w,info['counts'],info['funnel'],st['counts'],red['counts'])
    result['shared']=match(common)
    print(result['shared'])
    save('support',result)
    save('scaffold',store)
if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode and sys.argv[1:]==['count']):raise RuntimeError
    census()
