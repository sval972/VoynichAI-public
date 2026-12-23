"""Structural cross-check only, using saved eligible ordinals, never words."""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parents[1]/'reports/sheet_pair_coverage'


def read(name,pin=None):
    raw=(D/(name+'.json')).read_bytes()
    if pin:
        assert hashlib.sha256(raw).hexdigest()==pin
    return json.loads(raw)


def main():
    assert __debug__
    totals=read('coverage','1e43a6a4bb019ad285d12258fe66f20abae7f7553ec92e06ebf10729112b2f26')
    x=read('exposure',totals['exposure'])
    plan=read('roster',totals['roster'])
    parts=defaultdict(set)
    for group,split,h,_ in plan['design'].values():
        parts[h].add(split)
    order=sorted(parts,key=lambda h: ('+'.join(sorted(parts[h])),hashlib.sha256(b'pair-sheet-v1/'+h.encode()).hexdigest()))
    assert len(order)==48 and {h:i%5 for i,h in enumerate(order)}==plan['folds']
    print('sheet composition',Counter(tuple(sorted(v)) for v in parts.values()))
    assert len(x)==len({(r['w'],r['address']) for r in x})==5957
    for r in x:
        assert plan['design'][r['side']][:3]==[r[k] for k in ('group','split','sheet')]
        assert plan['folds'][r['sheet']]==r['fold']
        valid=set(r['usable'])
        assert valid<=set(range(r['slots']))
        assert all(not valid.intersection((j,j+1)) for j in r['uncertain'])
        if r['rule']=='strict':
            assert len(valid)==r['slots'] and not r['flags'] and r['eligible']
    for w in ('IT','ZL'):
        print(w,'extra rejects',Counter(t['rule'] for t in x if t['w']==w and t['eligible'] and t['rule']!='strict'))
    for arm in ('strict','local'):
        coords={}
        for w,product in totals[arm].items():
            rows=[r for r in x if r['w']==w]
            def positions(r):
                if arm=='strict' and r['rule']!='strict':
                    return []
                return [i for i in range(r['slots']-1) if {i,i+1}<=set(r['usable'])]
            coords[w]={(r['address'],r['kind'],r['slots'],i) for r in rows for i in positions(r)}
            def verify(selected,v):
                active=[r for r in selected if positions(r)]
                assert [len({r[k] for r in active}) for k in ('group','sheet','side')]==[v[k] for k in ('groups','sheets','sides')]
                assert len(active)==v['lines'] and len(selected)==v['ordinary']
                assert sum(len(positions(r)) for r in active)==v['pairs']
                assert sum(len({j for i in positions(r) for j in (i,i+1)}) for r in active)==v['paired_tokens']
            verify(rows,product['all'])
            for k,v in enumerate(product['folds']):
                verify([r for r in rows if r['fold']==k],v)
                for h,f in plan['folds'].items():
                    if f==k:
                        assert not any(r['sheet']==h and r['fold']!=k for r in rows)
            for s in ('train','validation'):
                verify([r for r in rows if r['split']==s],product[s])
            for hs,v in product['sheet_split'].items():
                verify([r for r in rows if r['sheet']+'/'+r['split']==hs],v)
        both=coords['IT']&coords['ZL']
        for w in coords:
            assert len(both)==totals[arm][w]['all']['common_pairs']
    print('separate reconstruction of sheet folds, edge losses and common locations passed')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit(2)
    main()
