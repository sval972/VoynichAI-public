"""Reconstruct all optima backward from saved, run-local token IDs. No corpus."""
from fractions import Fraction as F
from itertools import combinations,product,accumulate
from collections import Counter,defaultdict
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'reports/repeat_allocation'
def rebuild(t,row):
    families=[]
    anchors=[]
    stream=lambda w:0 if t['same'] else w
    fixed=[]
    possible=[]
    for w in range(2):
        a=set(t['ordinals'][w])
        fixed.append(a-set(t['doubt'][w]))
        possible.append(a)
        anchors.append((stream(w),tuple(sorted(a))))
    def variants(tag,lo,hi):
        return {(tag,tuple(sorted(lo|set(u)))) for k in range(len(hi-lo)+1) for u in combinations(hi-lo,k)}
    for i in range(2):families.append(variants(stream(i),fixed[i],possible[i]))
    joint=variants(0,fixed[0]&fixed[1],possible[0]|possible[1]) if t['same'] else families[0]|families[1]
    ids=row['ids']
    left=set(ids[2])
    assert ids[4]==list(range(len(row['words'])))
    tags=[(0 if t['same'] or i in left else 1,tuple(accumulate(x[0] for x in line[:-1])))
          for i,line in enumerate(row['words'])]
    for indices,family in zip(ids,[{anchors[0]},{anchors[1]},*families,joint],strict=True):
        assert len(indices)==len(family) and {tags[i] for i in indices}==family
    for tag in {x[0] for x in tags}:
        assert len({sum(v[0] for v in line) for i,line in enumerate(row['words']) if tags[i][0]==tag})==1

def ref(a,b):
    # Explicit ordered pairs of different slots, encountered by width.
    x,y=a[1:-1],b[1:-1]
    def freq(z,k):
        items=[v for n,v in z if n==k]
        return F(sum(i==j for i,j in combinations(items,2)),len(items)*(len(items)-1)//2)
    obs=0
    local=pool=F()
    for line in (x,y):
        for i in range(1,len(line)):
            obs+=line[i]==line[i-1]
            if line[i][0]==line[i-1][0]:
                local+=freq(line,line[i][0])
                pool+=freq(x+y,line[i][0])
    return obs-local,local-pool,obs-pool,obs,local,pool

def backwards(edges,choices,m,d):
    tail={q:(0,(q,)) for q in choices[-1]}
    for i in reversed(range(len(edges))):
        tail={q:min((d*edges[i][q,r][m]+x,(q,)+path) for r,(x,path) in tail.items())
              for q in choices[i]}
    best,path=min(tail.values())
    return d*best,path
def direct(edges,path,m):
    return sum(edge[p,q][m] for edge,p,q in zip(edges,path[:-1],path[1:],strict=True))
def read(name):return json.loads((P/name).read_bytes())
def verify(counts,runs,tot):
    assert [list(map(lambda row:row['key'],r['rows'])) for r in runs]==counts['chains']
    terms=defaultdict(list)
    modes=['IT','ZL','IT_optional','ZL_optional','joint']
    frames=('all','common')
    labels=('order','allocation','total')
    for run in runs:
        rows=run['rows']
        seen={}
        same=[]
        for row in rows:
            item=counts['rows'][row['key']]
            assert (item['sheet'],item['label'])==(run['sheet'],run['split'])
            same.append(item['same'])
            rebuild(item,row)
            for line in row['words']:
                assert len(line)>=4
                for width,sym in line:assert width>0 and seen.setdefault(sym,width)==width
        edges=[{(i,j):ref(x,y) for i,x in enumerate(a['words']) for j,y in enumerate(b['words'])}
               for a,b in zip(rows,rows[1:])]
        for frame in frames:
            expected=[i for i in range(len(edges)) if frame=='all' or same[i] and same[i+1]]
            assert [i for p in run[frame] for i in range(p['begin'],p['end'])]==expected
            assert all(p['end']<q['begin'] for p,q in zip(run[frame],run[frame][1:]))
            for p in run[frame]:
                start,end=p['begin'],p['end']
                sub=edges[start:end]
                for j,mode in enumerate(modes):
                    opts=[a['ids'][j] for a in rows[start:end+1]]
                    for m,label in enumerate(labels):
                        ans=[]
                        for b,d in enumerate((1,-1)):
                            v,path=backwards(sub,opts,m,d)
                            assert tuple(p['paths'][mode][m][b])==path and direct(sub,path,m)==v
                            ans.append(v)
                        spread=0
                        for k,z in enumerate(sub):
                            spread+=len({z[q,r][m] for q in opts[k] for r in opts[k+1]})>1
                        assert p['sums'][mode][m]==[str(ans[0]),str(ans[1]),spread]
                        terms[frame,mode,label].append((run['sheet'],run['split'],end-start,*ans,spread))
                    if j<2:
                        path=[q[0] for q in opts]
                        assert [str(direct(sub,path,i)) for i in (3,4,5)]==p['sums'][mode][3]
    for frame,mode,label in product(frames,modes,labels):
        data=terms[frame,mode,label]
        report=tot[frame][mode][label]
        def check(entries,shown):
            if not entries:
                assert shown is None
                return
            stock=defaultdict(lambda:[0,0,0,0])
            for h,s,n,lo,hi,d in entries:
                for i,v in enumerate((n,lo,hi,d)):stock[h][i]+=v
            rate=[sum(F(100*v[i],len(stock)*v[0]) for v in stock.values()) for i in (1,2)]
            assert list(map(F,shown[:2]))==rate
            assert shown[2:]==[sum(t[0] for t in stock.values()),sum(t[3] for t in stock.values()),
                               len(stock),sum(t[1]<t[2] for t in stock.values())]
        check(data,report['overall'])
        assert sum(t[2] for t in data)==counts['summary']['all']['links' if frame=='all' else 'identical_links']
        keys={h for h,*_ in data}
        assert set(report['sheets'])==set(report['omit_sheet'])==keys
        assert set(report['omit_quire'])=={h.split('-')[0] for h in keys}
        for rule,test in [('splits',lambda h,s,k:s==k),('sheets',lambda h,s,k:h==k),
                          ('omit_sheet',lambda h,s,k:h!=k),('omit_quire',lambda h,s,k:h.split('-')[0]!=k)]:
            for k,vals in report[rule].items():check([t for t in data if test(t[0],t[1],k)],vals)
        if mode=='joint' and frame=='all':
            assert report['priority']==(F(report['overall'][0])>F(1,2) and all(t and F(t[0])>0
              for r in ('omit_sheet','omit_quire') for t in report[r].values()))
    return sum(len(r['rows'])-1 for r in runs)
if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.argv[1:]==['audit']
    for path,h in read('freeze.json').items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    n=verify(read('counts.json'),read('run/paths.json'),read('run/means.json'))
    print('Verified forward and reverse for',n,'links')
    obj={f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in ('run/paths.json','run/means.json','counts.json','freeze.json')}
    receipt=P/'run/audit.json'
    if receipt.exists():assert read('run/audit.json')==obj
    else:
        with receipt.open('xb') as out:out.write(json.dumps(obj,indent=2).encode()+b'\n')
