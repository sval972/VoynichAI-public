"""Single count. No photographic inputs or output of individual responses."""
import sys,json
from collections import Counter,defaultdict
from itertools import accumulate,combinations
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import whole_order as o,sheet_pair_coverage as cov
from whole_order import s,need

def nested(x,y):
    if x is None:return 'missing'
    if x['locus_type']!=y['locus_type']:return 'kind'
    if s.admission(x)[0]!='strict':return 'IT_not_strict'
    a,b=x['segments'],y['segments']
    if not all(s.PLAIN.fullmatch(v) for v in b):return 'ZL_not_plain'
    if ''.join(a)!=''.join(b):return 'different_tape'
    cuts=lambda t:set(accumulate(map(len,t[:-1])))
    i=y['boundaries'].index('uncertain')
    fixed=cuts(b)-{sum(map(len,b[:i+1]))}
    missing=bool(fixed-cuts(a))
    extra=bool(cuts(a)-cuts(b))
    if missing or extra:
        return 'both' if extra and missing else 'missing_certain' if missing else 'additional'
    return len(a)-1-(len(b)-2)

def direct(x,y):
    if x is None or x['locus_type']!=y['locus_type'] or s.admission(x)[0]!='strict':return None
    b=y['segments'][:]
    if any(not s.PLAIN.fullmatch(t) for t in b):return None
    if x['segments']==b:return 1
    i,=[j for j,t in enumerate(y['boundaries']) if t=='uncertain']
    b[i:i+2]=[''.join(b[i:i+2])]
    return 0 if x['segments']==b else None

def check_pairs(rows,r):
    groups=defaultdict(list)
    for d,y in rows:groups[tuple(d[:3])].append((d[3],y))
    h=Counter()
    matches=0
    for v in groups.values():
        edges=[(i,j) for i,j in combinations(range(len(v)),2) if v[i][1]!=v[j][1]]
        matches+=len(edges)
        used=set()
        for a,b in edges:
            if a not in used and b not in used:
                h[v[a][0]]+=1
                used.update((a,b))
    # Any maximal matching is maximum in a complete bipartite graph.
    need((matches,sum(h.values()),len(h))==(r['comparisons'],r['disjoint'],r['sheets']))
    need(sorted(sum(h.values())-v for v in h.values())==[z[0] for z in r['sheet_loss']])
    q=Counter()
    for k,v in h.items():q[k.split('-')[0]]+=v
    need(sorted(sum(h.values())-v for v in q.values())==[z[0] for z in r['gathering_loss']])

def main():
    raw=(o.OUT/'order.json').read_bytes()
    need(o.sha256(raw).hexdigest()=='bea389ed42a94a5b6caaed3d50a337895e80d962b004fe26034fd465a7630147')
    order=json.loads(raw)
    grants,d,C,loss,cat=o.broad()
    need(order['selection']==o.bind(C) and loss==order['loss'] and cat==order['catalogue'])
    keep=dict(zip(sorted({t[0] for t in C.values()}),order['simple_flags'],strict=True))
    need(o.frames([(v,0) for v in C.values()],keep)==order['frames'])
    design,rows=s.read()
    need(d==design)
    _,exposure=cov.project(rows,cov.folds(d))
    geom=o.bf.geom
    need(exposure==geom.read('exposure',geom.read('coverage',geom.PIN)['exposure']))
    by={(r['source_id'],r['locus_id']):r for r,h,_ in rows if r['locus_id'] in C}
    reasons=defaultdict(Counter)
    retain=[]
    for k,v in C.items():
        it,z=by.get(('IT',k)),by['ZL',k]
        need(z['page']==v[0] and z['locus_type']==v[1] and len(z['segments'])-2==v[2])
        need(z['boundaries'].count('uncertain')==1 and s.admission(z)[0]=='uncertain')
        status=nested(it,z)
        need(direct(it,z)==(status if type(status)==int else None))
        for tag,flag in [('broad',True),('simple',keep[v[0]]),('simple_TS',keep[v[0]] and v[4] in ('T','S'))]:
            if flag:reasons[tag][status if type(status)==str else 'eligible']+=1
        if type(status)==int:retain.append((v,status))
    out=o.frames(retain,keep,True)
    for label,counts in reasons.items():
        need(counts['eligible']==out[label]['rows'] and sum(counts.values())==order['frames'][label]['rows'])
        check_pairs([(v,y) for v,y in retain if label=='broad' or (keep[v[0]] and
                     (label=='simple' or v[4] in ('T','S')))],out[label])
    o.save('opposition.json',dict(frames=out,loss=reasons))
    print(dict(reasons))
    o.show(out)

def test():
    from check_sheet_pair_input import made
    z=made('ZL',text='ab.c,de.f')
    for txt,k in [('ab.c.de.f',1),('ab.cde.f',0),('a.bc.de.f','both'),('ab.cd.e.f','additional'),
                  ('abc.de.f','missing_certain'),('ab.c,def','IT_not_strict'),('ab.c.dd.f','different_tape')]:
        a=made(text=txt)
        assert nested(a,z)==k and direct(a,z)==(k if type(k)==int else None)
    assert nested(None,z)=='missing'
    assert nested(made(),made('ZL',text='a.b?,d'))=='ZL_not_plain'
    from itertools import product
    for y in product((0,1),repeat=8):
        r=[(('a'+str(i//4),'P0',2,'q'+str(i//4)+'-1','S','train'),t) for i,t in enumerate(y)]
        check_pairs(r,o.tally(r,True))
    print('PASS nesting, ties, opposite matching and omissions')
if __name__=='__main__':
    need(sys.flags.isolated and sys.flags.no_site and __debug__ and sys.argv[1:] in (['test'],['count']))
    test()
    if sys.argv[1]=='count':main()
