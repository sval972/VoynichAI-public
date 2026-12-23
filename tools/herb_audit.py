"""Offline readback from anonymous sheet counts using common integer denominators."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from pathlib import Path
from math import lcm
import json,hashlib,sys
P=Path(__file__).resolve().parents[1]/'reports/herb_contrast'
CELLS=['H1','P1','H2','B2']
def block(x,y):
    n=len(x)
    sx,sy=sum(x),sum(y)
    mx,my=sum(a*a for a in x),sum(a*a for a in y)
    mu=sx*sy/n
    e2=mx*my/n
    if n>1:e2+=(sx*sx-mx)*(sy*sy-my)/(n*(n-1))
    # Greedy removal of smallest x, then largest/smallest available y.
    lo=hi=Q(0)
    ys=sorted(y)
    for i,a in enumerate(sorted(x)):
        lo+=a*ys[n-1-i]
        hi+=a*ys[i]
    var=e2-mu*mu
    assert var>=0
    return dict(mean=mu,variance=var,low=lo,high=hi,types=n,blocks=1,
        movable=n if n>1 else 0,active=int(var>0),active_types=n if var else 0,
        forced=mu if not var else Q(0),singleton=mu if n==1 else Q(0))
def match(d,check):
    assert set(d)==set(check)
    for k,v in d.items():assert Q(v)==check[k]
def verify(s,rep,delete):
    counts={}
    by=defaultdict(set)
    hits=Counter()
    support=True
    for c in CELLS:
        sizes={h:sum(t[2] for t in a) for h,a in s.get(c,{}).items() if h!=delete and h.split('-')[0]!=delete}
        assert [len(sizes),sum(sizes.values())]==rep['cells'][c]
        support&=len(sizes)>=2 and sum(sizes.values())>=50
        scale=lcm(*sizes.values())
        bags=defaultdict(Counter)
        for h,n in sizes.items():
            for z,t,b in s[c][h]:
                bags[z][t]+=b*(scale//n)
                by[z].add(c)
                if c in ['H2','B2']:hits[t]+=1
        counts[c]=bags,len(sizes)*scale
    assert rep['supported']==support
    r=rep['out']
    if any(not den for _,den in counts.values()):
        assert r is None
        return
    common={z for z,v in by.items() if len(v)==4}
    assert r['n_shapes']==len(common)
    wt=Q()
    scores=[Q() for _ in range(4)]
    mass=[Q() for _ in range(4)]
    stats={'shape':Counter(),'occupancy':Counter()}
    D=Q()
    if delete=='full':assert set(r['table'])==common
    for z in common:
        ns=[sum(bags[z].values()) for bags,den in counts.values()]
        m=[Q(n,den) for n,(_,den) in zip(ns,counts.values())]
        factor=min(m)
        wt+=factor
        mass=[a+b for a,b in zip(mass,m)]
        p=[t[z] for t,n in counts.values()]
        ss=[Q() for _ in range(4)]
        pool=defaultdict(list)
        row=Q()
        names=set().union(*p)
        if delete=='full':
            item=r['table'][z]
            assert Q(item['weight'])==factor and list(map(Q,item['masses']))==m
            assert set(item['terms'])==set(map(str,names))
        for t in names:
            a,b,c,d=[Q(v[t],n) for v,n in zip(p,ns)]
            left=1000*factor*(a-b)
            y=c-d
            row+=left*y
            for j,f in enumerate([a*c,a*d,b*c,b*d]):ss[j]+=1000*factor*f
            if delete=='full':
                assert list(map(Q,item['terms'][str(t)]))==[left,y,left*y]
                if hits[t]:
                    pool['shape',0].append((left,y))
                    pool['occupancy',hits[t]].append((left,y))
        D+=row
        scores=[x+y for x,y in zip(scores,ss)]
        if delete=='full':
            assert row==Q(item['D']) and ss==list(map(Q,item['scores']))
            per={k:Counter() for k in stats}
            for (k,_),pairs in pool.items():per[k].update(block(*zip(*pairs)))
            for k in stats:
                match(item['controls'][k],per[k])
                stats[k].update(per[k])
    assert wt==Q(r['weight']) and scores==list(map(Q,r['scores'])) and D==Q(r['D'])
    assert list(map(Q,r['outside']))==[1-v for v in mass] and list(map(Q,r['trim']))==[v-wt for v in mass]
    assert list(map(Q,r['margins']))==[scores[0]-scores[1],scores[0]-scores[2]]
    if delete=='full':
        for name,b in stats.items():match(r['controls'][name],b)
def audit(saved,res,meta):
    passed=True
    widths={}
    for w in ('IT','ZL'):
        for arm in ('local','strict'):
            s=saved[w][arm]
            r=res[w]['arms'][arm]
            sheets=[]
            for c in CELLS:
                actual={}
                for h,records in s.get(c,{}).items():
                    seen=set()
                    sheets.append(h)
                    nums=Counter()
                    for z,t,n in records:
                        assert t not in seen and n>0 and widths.setdefault(t,z)==z
                        seen.add(t)
                        nums[z]+=n
                    actual[h]=dict(nums)
                assert actual==meta[w][arm]['shapes'][c]
            assert len(set(sheets))==len(sheets)
            assert set(r)=={'full',*sheets,*(h.split('-')[0] for h in sheets)}
            for k,v in r.items():verify(s,v,k)
        r=res[w]['arms']['local']
        top=r['full']['out']
        d=Q(top['D'])
        s=top['controls']['shape']
        margin=d-Q(s['mean'])
        V=Q(s['variance'])
        strict=res[w]['arms']['strict']['full']
        z=strict['out']
        checks=dict(positive=d>0,margins=all(Q(v)>0 for v in top['margins']),
            identity=V>0 and margin>0 and margin**2>=4*V,
            deletions=all(r[k]['out'] and Q(r[k]['out']['D'])>0 for k in r if '-' in k),
            strict=bool(z and strict['supported'] and Q(z['weight'])>0 and Q(z['D'])>0 and all(Q(v)>0 for v in z['margins'])))
        assert checks==res[w]['checks']
        passed &= all(checks.values())
    return passed
def main():
    read=lambda k:json.loads((P/k).read_bytes())
    for p,h in read('freeze.json').items():assert hashlib.sha256((P.parents[1]/p).read_bytes()).hexdigest()==h
    data=read('run/counts.json')
    res=read('run/contrasts.json')
    passed=audit(data,res,read('opportunity.json')['counts'])
    assert (P/'run/nominees.json').exists()==passed
    files=['run/counts.json','run/contrasts.json','opportunity.json','freeze.json']
    if passed:
        files.append('run/nominees.json')
        def positive(w):return {int(t):Q(g) for v in res[w]['arms']['local']['full']['out']['table'].values()
              for t,(a,b,g) in v['terms'].items() if Q(a)>0 and Q(b)>0}
        a,b=map(positive,('IT','ZL'))
        assert sorted(map(int,read(files[-1])))==sorted(sorted(a.keys()&b.keys(),key=lambda t:(-min(a[t],b[t]),t))[:5])
    evidence={f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in files}
    path=P/'run/audit.json'
    if path.exists():assert json.loads(path.read_bytes())==evidence
    else:
        with path.open('xb') as f:f.write(json.dumps(evidence,indent=1).encode()+b'\n')
    print('Verified opportunities, similarities, both controls and all omissions. Full pass:',passed)
if __name__=='__main__':
    assert sys.flags.isolated and sys.flags.no_site and __debug__ and sys.argv[1:]==['audit']
    main()
