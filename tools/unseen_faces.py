"""Independent upper bound from authorized layout metadata. No image or outcome input."""
from collections import Counter,defaultdict
from itertools import combinations,product
from functools import lru_cache
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from same_word_capacity import pins
from plant_swap_support import records

def select(rows):
    assert len({(r['leaf'],r['face']) for r in rows})==len(rows)
    sheet=defaultdict(list)
    lost=Counter()
    leaf=defaultdict(list)
    for r in rows:
        assert r['hand']==r['davis'] and r['hand'] in tuple('12345')
        assert r['variety'] in ('A','B') and r['section']=='H' and r['face'] in ('r','v')
        leaf[r['leaf']].append(r)
    for v in leaf.values():
        if len(v)<2:
            lost['missing face']+=1
            continue
        a,b=v
        assert a['sheet']==b['sheet']
        if any(a[k]!=b[k] for k in ('split','hand','variety')):
            lost['different stratum']+=1
            continue
        short=[w for w in ('IT','ZL') if min(a[w],b[w])<44]
        if short:
            lost['short '+'+'.join(short)]+=1
            continue
        h=a['sheet']
        sheet[h].append((h.split('-')[0],a['hand'],a['variety'],a['split']))
    return dict(sheet),dict(lost)

def capacity(d):
    # Unused sheets can always be assigned arbitrarily without reducing capacity.
    ways=Counter(sum(n//2 for n in Counter(t).values()) for t in product(*d.values()))
    @lru_cache(None)
    def direct(rem):
        if len(rem)<2:return 0
        a,*other=rem
        out=direct(tuple(other))
        for b in other:
            if set(d[a]).intersection(d[b]):
                out=max(out,1+direct(tuple(k for k in other if k!=b)))
        return out
    assert direct(tuple(sorted(d)))==max(ways)
    return max(ways),dict(ways)

def test():
    for n in range(6):
        for v in product([['A'],['B'],['A','B']],repeat=n):capacity(dict(enumerate(v)))
    assert capacity({1:['A','B'],2:['B'],3:['A']})[0]==1
    r=dict(leaf=1,face='r',hand='1',davis='1',split='train',section='H',variety='A',IT=44,ZL=44,sheet='q1-1')
    for changes,ok in [({},True),({'ZL':43},False),({'IT':43},False),({'split':'validation'},False),
                       ({'hand':'2','davis':'2'},False),({'variety':'B'},False)]:
        assert bool(select([r,dict(r,face='v',**changes)])[0])==ok
    assert not select([r])[0]
    try:select([r,r])
    except AssertionError:pass
    else:raise AssertionError

def measure():
    pins()
    rows=records()
    d,lost=select(rows)
    independent=Counter()
    for a,b in combinations(rows,2):
        if a['page'][:-1]==b['page'][:-1] and all(a[t]==b[t] for t in ('split','davis','variety')):
            if min(a['IT'],a['ZL'],b['IT'],b['ZL'])>=44:independent[a['sheet']]+=1
    assert independent==Counter({k:len(v) for k,v in d.items()})
    assert sum(lost.values())+sum(independent.values())==41
    omitted={h:capacity({k:v for k,v in d.items() if k!=h})[0] for h in sorted(d)}
    bystratum=Counter('.'.join(v) for items in d.values() for v in items)
    return dict(leaves=sum(independent.values()),sheets=len(d),gatherings=len({h.split('-')[0] for h in d}),
                lost=lost,strata=bystratum,per_sheet=d,capacity=capacity(d),after_loss=omitted)

if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['test'],['count'],['check'])
    test()
    if sys.argv[1]!='test':
        b=(json.dumps(measure(),sort_keys=True,indent=1)+'\n').encode()
        p=Path(__file__).resolve().parents[1]/'reports/unseen/faces.json'
        if sys.argv[1]=='count':
            with p.open('xb') as f:f.write(b)
        assert b==p.read_bytes()
        print(b.decode())
    print('ok')
