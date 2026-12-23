"""Irish successor control. Exposed TRAIN only. Anonymous summaries."""
from collections import Counter,defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import irish_prefix_discovery as m

OUT=m.OUT.parent/'irish_successor'
DIRECTIONS=('NA','AN')


def encode(obj):
    return (json.dumps(obj,sort_keys=True,indent=1)+'\n').encode()


def save(label,obj):
    OUT.mkdir(exist_ok=True)
    path=OUT/(label+'.json')
    raw=encode(obj)
    if path.exists():
        assert path.read_bytes()==raw
    else:
        with path.open('xb') as f:
            f.write(raw)
    print(label,len(raw),sha256(raw).hexdigest())


def band(n):
    assert n>0
    return n.bit_length()-1


def related(x,y):
    return x[1:]==y or y[1:]==x


def choose(rx,dx):
    # Only predecessor counts. No attached successors.
    pools=defaultdict(set)
    longer=defaultdict(set)
    for d,n in dx.items():
        assert d and n>0
        if len(d)>1:
            longer[d[1:]].add(d)
        pools[len(d)].add(d)
        pools[len(d),d[-1]].add(d)
        pools[len(d),d[-1],band(n)].add(d)
    raw={'L':[],'S':[]}
    for r in sorted(rx):
        if len(r)>1 and r[1:] in dx:
            raw['L'].append((r,r[1:]))
        raw['S'].extend((r,d) for d in sorted(longer[r]))
    offers=[]
    stages={}
    for way,edges in raw.items():
        counts=Counter({k:0 for k in ('length','ending','band','substitution','receiver_removed','clean')})
        for r,d in edges:
            assert r!=d and related(r,d)
            n=len(d)
            counts['length']+=len(pools[n])>1
            counts['ending']+=len(pools[n,d[-1]])>1
            group=pools[n,d[-1],band(dx[d])]
            counts['band']+=len(group)>1
            diff=[w for w in group if sum(a!=b for a,b in zip(d,w))==1]
            counts['substitution']+=bool(diff)
            diff=[w for w in diff if w!=r]
            counts['receiver_removed']+=bool(diff)
            keep=tuple(sorted(w for w in diff if not related(w,r)))
            if keep:
                offers.append((way,r,d,keep))
                counts['clean']+=1
        total={r for r in rx if way=='S' or len(r)>1}
        found=Counter(r for r,d in edges)
        stages[way]=dict(receiver_types=len(rx),length_ok=len(total),with_relative=len(found),
                         no_relative=len(total)-len(found),raw_edges=len(edges),
                         raw_multiple=sum(x>1 for x in found.values()),steps=dict(counts))
    assert len({(r,d) for way,r,d,cs in offers})==len(offers)
    return offers,stages


def transitions(data):
    bank=defaultdict(Counter)
    for _,_,a,b in data:
        bank[a][b]+=1
    return dict(bank)


def collide(a,b):
    return F(sum(v*b[k] for k,v in a.items()),a.total()*b.total())


def avg(v):
    return sum(v,F(0))/len(v) if v else None


def num(x):
    return None if x is None else round(float(x),10)


@dataclass(frozen=True)
class Edge:
    way:str
    r:str
    d:str
    cs:tuple
    nr:int
    nd:int
    alt:F
    control:F
    both:bool
    overlap:int
    outside:int

    @property
    def diff(self):
        return self.alt-self.control

    @property
    def short(self):
        return self.d if self.way=='L' else self.r

    @property
    def letter(self):
        return (self.r if self.way=='L' else self.d)[0]

    @property
    def cell(self):
        return self.way,self.letter,len(self.short),band(self.nr),band(self.nd)


def contrast(offers,rx,dx):
    out=[]
    for way,r,d,cs in offers:
        a,b=rx[r],dx[d]
        union=set().union(*(dx[c] for c in cs))
        outside=sum(n for k,n in a.items() if k not in union and k not in b)
        out.append(Edge(way,r,d,cs,a.total(),b.total(),collide(a,b),avg([collide(a,dx[c]) for c in cs]),
                        bool(union.intersection(b)),len(union.intersection(b)),outside))
    return out


def result(v):
    uses=Counter(k for e in v for k in e.cs)
    multi=Counter(e.r for e in v)
    size={x.r:x.nr for x in v}
    return dict(edges=len(v),receivers=len(multi),donors=len({e.d for e in v}),
                short=len({e.short for e in v}),multiple=sum(x>1 for x in multi.values()),
                max_alternatives=max(multi.values(),default=0),positions=sum(size.values()),
                multi_positions=sum(n for k,n in size.items() if multi[k]>1),
                expanded_positions=sum(e.nr for e in v),outside=sum(e.outside for e in v),
                links=uses.total(),controls=len(uses),reused=sum(x>1 for x in uses.values()),
                max_reuse=max(uses.values(),default=0),overlap_edges=sum(e.both for e in v),
                overlap_types_per_edge_sum=sum(e.overlap for e in v),
                alt=num(avg([e.alt for e in v])),control=num(avg([e.control for e in v])),
                mean=num(avg([e.diff for e in v])),
                positive=sum(e.diff>0 for e in v),negative=sum(e.diff<0 for e in v),
                zero=sum(e.diff==0 for e in v),both_hit=sum(e.alt>0 and e.control>0 for e in v),
                neither=sum(e.alt==e.control==0 for e in v),
                initials={c:sum(e.letter==c for e in v) for c in 'hg'})


def surface(data):
    all_edges={}
    output={}
    for d,r in DIRECTIONS:
        nr,nd=[Counter(x[2] for x in data[p]) for p in (r,d)]
        offers,stages=choose(nr,nd)
        v=contrast(offers,transitions(data[r]),transitions(data[d]))
        all_edges[d+r]=v
        output[d+r]=dict(steps=stages,donor_forms=len(nd),receiver_forms=len(nr),
                          donor_pairs=nd.total(),receiver_pairs=nr.total(),
                          **{k:result([e for e in v if e.way in k]) for k in ('L','S','LS')})
    return output,all_edges


def dictionary(tags):
    byform=defaultdict(set)
    for w,l,_ in tags.values():
        byform[w].add(l)
    return {k:(v-{'_',''},bool(v&{'_',''})) for k,v in byform.items()}


def classification(r,d):
    ambiguous=any(len(v)>1 for v,t in [r,d])
    missing=r[1] or d[1]
    if missing or ambiguous:
        return ('both' if missing and ambiguous else 'missing' if missing else 'ambiguous')
    assert len(r[0])==len(d[0])==1
    return 'same' if r[0]==d[0] else 'different'


def means(group):
    return {k:avg([e.diff for e in group[k]]) for k in ('same','different')}


def comparison(grades):
    z=defaultdict(lambda:defaultdict(list))
    allv=defaultdict(list)
    for x,k in grades:
        z[x.cell][k].append(x)
        allv[k].append(x)
    mixed=[g for g in z.values() if g['same'] and g['different']]
    pooled=means(allv)
    groups=[means(g) for g in mixed]
    def diff(d):
        return d['same']-d['different'] if None not in d.values() else None
    est={k:avg([s[k] for s in groups]) for k in pooled}
    return dict(raw_same=pooled['same'],raw_different=pooled['different'],raw_gap=diff(pooled),
                same=est['same'],different=est['different'],gap=diff(est),
                strata=len(z),mixed=len(mixed),**{k+'_short':len({e.short for g in mixed for e in g[k]})
                                                  for k in pooled}),mixed


def assess(v,rt,dt):
    g=[(e,classification(rt[e.r],dt[e.d])) for e in v]
    valid=[(x,k) for x,k in g if k in ('same','different')]
    base,mixed=comparison(valid)
    drop=[comparison([(x,k) for x,k in valid if x.short!=w])[0] for w in {x.short for x,k in valid}]
    keys=['same_short','different_short','mixed','raw_same','same','gap']
    def brief(key):
        known=[s[key] for s in drop if s[key]!=None]
        return dict(min=num(min(known)) if known else None,max=num(max(known)) if known else None,
                    undefined=len(drop)-len(known),nonpositive=sum(x<=0 for x in known))
    def support(z):
        return min(z['same_short'],z['different_short'])>=20
    def success(z):
        return all(z[k] is not None and z[k]>0 for k in ('raw_same','same','gap'))
    out=dict(full={k:num(x) if isinstance(x,F) else x for k,x in base.items()},
             omissions=len(drop),deletions={k:brief(k) for k in keys},support=support(base),
             support_after=sum(support(s) for s in drop),positive=success(base),positive_after=sum(success(s) for s in drop),
             shortfall=sum(not support(s) for s in drop),status=dict(Counter(k for x,k in g)),
             control=dict(Counter(classification(rt[e.r],dt[c]) for e in v for c in e.cs)),
             shared_control_edges=sum(any(classification(rt[e.r],dt[c])=='same' for c in e.cs) for e in v))
    for side,forms,info in [('receiver',{x.r for x in v},rt),('donor',{x.d for x in v},dt)]:
        out[side]=dict(missing=sum(info[t][1] for t in forms),ambiguous=sum(len(info[t][0])>1 for t in forms))
    for k in ('same','different'):
        out[k]=result([e for e,t in valid if t==k])
        kept=[e for group in mixed for e in group[k]]
        out[k+'_matched']=result(kept)
        out[k+'_matched']['short_hg']={c:len({e.short for e in kept if e.letter==c}) for c in 'hg'}
    out['shared_shorts']=len(set.intersection(*({e.short for g0 in mixed for e in g0[k]} for k in ('same','different'))))
    return out


def annotate(edges,tags):
    book={p:dictionary(x) for p,x in tags.items()}
    return {d+r:{k:assess([e for e in edges[d+r] if e.way in k],book[r],book[d]) for k in ('L','S','LS')}
            for d,r in DIRECTIONS}


if __name__=='__main__':
    assert __debug__
    mode=sys.argv[1:]
    assert mode in (['surface'],['lemma'])
    x,_,_=m.get()
    raw,edges=surface(x)
    if mode==['surface']:
        save('surface',raw)
    else:
        assert encode(raw)==(OUT/'surface.json').read_bytes()
        data,_,tags=m.get(True)
        assert x==data
        save('lemma',annotate(edges,tags))
