"""Read-only E2448 aggregate verification. No producer, panel list or model."""
import json
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_coverage as pc


def checkblock(cells, reported):
    # Distinct labels on a unit, then cross-products between occupied cells.
    profile_set = sorted({p for group in cells for p in group})
    positive = [{p:n for p,n in group.items() if n} for group in cells]
    size = [sum(group.values()) for group in positive]
    assert min(size)>0
    assert len(size)==reported['units'] and sum(size)==reported['panels']
    assert dict(Counter(size))==reported['size_histogram']
    assert sum(n>1 for n in size)==reported['repeated_units']
    assert sum(size)-size.count(1)==reported['repeated_panels']
    assert sum(n*n-n for n in size)==2*reported['panel_pairs']
    for label,idx in [('profile',None),('illustration',2),('variety',1),('hand',0)]:
        unlike=[]
        comparisons=[(a,b) for a,b in combinations(profile_set,2) if idx is None or a[idx]!=b[idx]]
        for group in positive:
            unlike.append(sum(group.get(a,0)*group.get(b,0) for a,b in comparisons))
        assert reported[label]['multi_label_units']==len(size)-unlike.count(0)
        assert reported[label]['unlike_pairs']==sum(unlike)
        assert reported[label]['mixed_panels']==sum(n for n,u in zip(size,unlike) if u)


def toys():
    # Absent profiles in the retained counts must be treated as zero.
    rows = [Counter({'1AH':1}),Counter({'1AH':1,'1AP':1}),
            Counter({'2BH':1, '1AH':1})]
    all_counts = sum(rows,Counter())
    v = ((all_counts,(3,2)),{
        'sheet': {'a-1':(all_counts-rows[0],(2,2)),
                  'a-2':(all_counts-rows[1],(2,2)),
                  'b-1':(all_counts-rows[2],(2,1))},
        'gathering': {'a':(rows[2],(1,1)), 'b':(rows[0]+rows[1],(2,1))}})
    result = pc.contributions(v)
    assert list(result['sheet'].values())==rows
    assert result['gathering']['b']==rows[-1]
    assert not pc.summarise([Counter(),rows[0]])['repeated_units']
    one={'a':rows[0],'b':rows[1]}
    pc.check_partition(one,{'a':rows[0]}, {'b':rows[1]})
    for bad in ({},{'b':rows[2]},{'a':Counter(),'b':rows[1]}):
        try:
            pc.check_partition(one,{'a':rows[0]},bad)
        except ValueError:
            pass
        else:
            raise AssertionError('split failure')
    for key in ('sheet','gathering'):
        broken = {k:dict(d) for k,d in v[1].items()}
        broken[key].popitem()
        try:
            pc.contributions((v[0],broken))
        except ValueError:
            pass
        else:
            raise AssertionError('missing deletion accepted')
    for n in product(range(3),repeat=4):
        if sum(n):
            c = Counter(dict(zip(('1AH','1AP','1BP','2BP'),n)))
            checkblock([c],pc.summarise([c]))
    return 80


def independent(raw,r):
    panels = {}
    membership = {}
    for scope in pc.SCOPES:
        data=json.loads(raw[scope])
        init=data['initial']['counts']
        panels[scope]=sum(init.values())
        membership[scope]={}
        for level in pc.LEVELS:
            cells={}
            for key,record in data['deletions'][level].items():
                left=record['counts']
                assert set(left)<=set(init)
                cells[key]={p:n-left.get(p,0) for p,n in init.items()}
                assert min(cells[key].values())>=0
            checkblock(list(cells.values()),r[scope][level])
            membership[scope][level]={key:sum(cell.values()) for key,cell in cells.items()}
    assert panels['train']+panels['validation']==panels['all']
    for level in pc.LEVELS:
        a,t,v=(membership[s][level] for s in pc.SCOPES)
        shared=sum(t.get(k,0)>0 and v.get(k,0)>0 for k in a)
        want=r['overlap'][level]
        assert shared==len(t)+len(v)-len(a)==want['shared']
        assert sum(t[k] for k in t if k in v)==want['train_panels']
        assert sum(v[k] for k in v if k in t)==want['validation_panels']
        assert (len(a)-len(v),len(a)-len(t))==(want['train_only'],want['validation_only'])
        assert sum(t[k]*v.get(k,0) for k in t)==(r['all'][level]['panel_pairs']
            -r['train'][level]['panel_pairs']-r['validation'][level]['panel_pairs'])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('requires checks enabled')
    print(toys(),'synthetic histograms plus omission tests')
    if sys.argv[1:]==['published']:
        raw=pc.pinned()
        independent(raw,pc.audit(raw))
        print('published totals agree')
    elif sys.argv[1:]:
        raise SystemExit('unknown mode')
