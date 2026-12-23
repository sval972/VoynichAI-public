"""Frozen generalization diagnostics on the exposed TRAIN pools only."""
from collections import Counter,defaultdict
from math import lcm,prod
from fractions import Fraction as F
from pathlib import Path
import sys,json
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parent))
import irish_prefix_discovery as m

ROOT=m.OUT.parent/'irish_withholding'
BLOCKS=('none','a','b','ab')


def save(name,obj):
    raw=(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=1)+'\n').encode()
    ROOT.mkdir(exist_ok=True)
    path=ROOT/(name+'.json')
    if path.exists():
        assert path.read_bytes()==raw
    else:
        with path.open('xb') as f:
            f.write(raw)
    print(name,len(raw),sha256(raw).hexdigest(),flush=True)


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def data(annotated=False):
    for k,h in [('donors','6898c55c0cb0e6d4bcf3ad13328c697bac13aaadfc72d4c1512f957339c76e41'),
                ('transfer','c61f4f7cc2515dff0160bc6fbc66b107d70030187b7660478f62f62dff183326')]:
        assert sha256((m.OUT/(k+'.json')).read_bytes()).hexdigest()==h
    x,_,tags=m.get(annotated)
    allrows={p+c:list(m.slots(x[p],c)) for p in 'NA' for c in 'hg'}
    return {k:m.choose(v,'unique') for k,v in allrows.items()},allrows,tags


def aggregate(config):
    return m.summarize(list(config.values()))


def by_initial(config):
    groups=defaultdict(list)
    for b,z in config.items():
        groups[b[0]].append(z)
    return {a:m.summarize(v)[0] for a,v in groups.items()}


def opening(rows):
    bank=m.cells(rows)
    total,parts=m.fit(bank)
    cue=m.rules(total,{})[0]
    z={b:m.stats(v,m.rules(total,parts.get(b,{}))[0]) for b,v in bank.items()}
    classes=by_initial(z)
    elected=sorted({k for k,v in classes.items() if v['positive'] and
                    prod(m.odds(*t) for b,t in z.items() if b.startswith(k))>1})
    return dict(cue=sorted(cue),selected=elected,classes=classes,overall=aggregate(z)[0])


def train():
    rows,_,_=data()
    out={k:opening(v) for k,v in rows.items()}
    for (p,c),z in out.items():
        s=m.read('donors')[p]['unique_set']['details'][c]
        assert s['fitted']==z['cue'] and all(s[k]==x for k,x in z['overall'].items())
    save('classes',out)


def block(a,b,mode):
    return frozenset([a]*('a' in mode)+[b]*('b' in mode))


class Bank:
    """A deletion changes at most two slots per surviving cell."""
    def __init__(self,rows):
        self.n=len(rows)
        self.ids=defaultdict(set)
        self.endings=defaultdict(set)
        self.left=defaultdict(set)
        self.cells={}
        self.keys=defaultdict(set)
        for j,(_,_,l,a,b,h) in enumerate(rows):
            self.ids[a].add(j)
            self.ids[b].add(j)
            self.left[a].add(j)
            self.endings[l[-1]].add(j)
        sizes={1}
        for b,v in m.cells(rows).items():
            n=len(v)
            records={x[3]:(x[2][-1],x[-1]) for x in v}
            assert len(records)==n
            marks=sum(z for e,z in records.values())
            if marks in (0,n):
                continue
            sizes.update(range(max(1,n-2),n+1))
            self.cells[b]=n,marks,records,Counter(e for e,z in records.values()),Counter(e for e,z in records.values() if z)
            for a in set(records)|{b}:
                self.keys[a].add(b)
        self.scale=lcm(*sizes)
        self.factor={k:self.scale//k for k in sizes}
        self.totals=Counter()
        for b,(n,i,_,freq,hits) in self.cells.items():
            for e,y in freq.items():
                self.totals[e]+=(hits[e]*n-i*y)*self.factor[n]

    def value(self,e,stop,trace=None):
        value=self.totals[e]
        for b in set().union(*(self.keys.get(k,()) for k in stop)):
            n,i,v,f,t=self.cells[b]
            y=f[e]
            if not y and trace is None:
                continue
            u=t[e]
            value-=(u*n-i*y)*self.factor[n]
            if b in stop:
                if trace is not None:
                    trace[b]=0
                continue
            for a in stop:
                if a in v:
                    letter,z=v[a]
                    n-=1
                    i-=z
                    if letter==e:
                        y-=1
                        u-=z
            if n:
                value+=(u*n-i*y)*self.factor[n]
            if trace is not None:
                trace[b]=(u*n-i*y)*self.factor[n] if n else 0
        return value

    def predict(self,e,a,b,mode):
        stop=block(a,b,mode)
        gone=set().union(*(self.ids.get(k,()) for k in stop))
        absent=self.endings.get(e,set()).issubset(gone)
        if 'a' in mode:
            assert self.left.get(a,set()).issubset(gone)
        value=self.value(e,stop)
        assert not absent or value==0
        return value>0,absent,self.n==len(gone)


def configs(rows,bits):
    return {b:(len(v),sum(t[-1] for t,y in v),sum(y for t,y in v),
               sum(t[-1] for t,y in v if y)) for b,v in grouped(rows,bits).items()}


def grouped(rows,bits):
    v=defaultdict(list)
    for t,y in zip(rows,bits,strict=True):
        v[t[4]].append((t,y))
    return v


def arm(rows,bits):
    z=configs(rows,bits)
    s,total=aggregate(z)
    # Each retained left key occurs at most once per base.
    effects=defaultdict(lambda:F(1))
    for b,v in grouped(rows,bits).items():
        n,i,y,t=z[b]
        before=m.odds(n,i,y,t)
        assert len({x[3] for x,u in v})==n
        for x,u in v:
            h=x[-1]
            effects[x[3]]*=before/m.odds(n-1,i-h,y-u,t-u*h)
    worst=total/max(effects.values(),default=F(1))
    return dict(**s,worst=m.bit(worst),worst_positive=worst>1,predecessors=len(effects))


def interventions(train,test,expected):
    bank=Bank(train)
    out={}
    original=[l[-1] in expected for _,_,l,a,b,z in test]
    for mode in BLOCKS:
        preds=[bank.predict(l[-1],a,b,mode) for _,_,l,a,b,z in test]
        bits=[x[0] for x in preds]
        if mode=='none':
            assert bits==original
        out[mode]=dict(arm(test,bits),on=sum(bits),
                       lost=sum(x and not y for x,y in zip(original,bits)),
                       gained=sum(y and not x for x,y in zip(original,bits)),
                       absent=sum(x[1] for x in preds),empty_bank=sum(x[2] for x in preds))
    uniform=arm(test,[False]*len(test))
    assert uniform['exact']==m.digest(F(1))
    out.update(whole_when_left_blocked=uniform,identical=sum(a==b for _,_,_,a,b,h in test),
               empty_left=sum(not a for _,_,_,a,b,h in test))
    return out


def ident(group):
    return {a for a,r in group.items() if r['variable']}


def restrict(test,known,donor):
    bits=[l[-1] in donor['cue'] for _,_,l,a,b,z in test]
    z=configs(test,bits)
    cls=by_initial(z)
    active=ident(cls)
    dd=ident(donor['classes'])
    universe=set(cls)|set(donor['classes'])
    incl=set(donor['selected'])
    result=dict(classes=cls,receiver=sorted(cls),universe=sorted(universe),active=sorted(active),
                irrelevant=sorted(universe-active),joint_irrelevant=sorted(universe-(active|dd)),
                tied_but_active=sorted(a for a in active if cls[a]['exact']==m.digest(F(1))))
    for key,cells in [('full',z),('new',{b:x for b,x in z.items() if b not in known})]:
        keep={b:x for b,x in cells.items() if b[0] in incl}
        drop={b:x for b,x in cells.items() if b[0] not in incl}
        u,first=aggregate(keep)
        v,second=aggregate(drop)
        combined,total=aggregate(cells)
        assert first*second==total
        result[key]=dict(included=u,excluded=v,unrestricted=combined,
                         difference=m.bit(1/second),improved=second<1)
    return result


def run():
    stored=read('classes')
    rows,eligible,_=data()
    result={}
    for d,r in ('NA','AN'):
        for c in 'hg':
            donor=stored[d+c]
            test=rows[r+c]
            control=interventions(rows[d+c],test,donor['cue'])
            control['forced']=sum(t[4].startswith(c) for t in test)
            limited=restrict(test,{t[4] for t in eligible[d+c]},donor)
            assert limited['full']['unrestricted']['exact']==control['none']['exact']
            if c=='h':
                prev=m.read('transfer')[d+'/h/open/unique/set']
                assert all(control['none'][k]==v for k,v in prev['full'].items())
                assert control['none']['worst']==prev['drop']['worst']
            result[d+c]=dict(blocks=control,opening=limited)
            print('checked',d+c,flush=True)
    save('surface',result)


if __name__=='__main__':
    assert __debug__
    {'classes':train,'surface':run}[sys.argv[1]]()
