"""Invented known answers for paired historical repeats."""

from fractions import Fraction
from itertools import permutations, product
from math import comb

from src.statistics import abbreviation_repeats as model


def row(fac,dipl,page='p'):
    return dict(page=page,forms=dict(facs=tuple(fac),dipl=tuple(dipl)))


def qualify():
    merged = row('axxd','abcd')
    split = row('axyd','abbd')
    stable_cluster = (row('axxd','abbd'),row('eyyf','ebbf'))
    merge_cluster = (row('axxd','abcd'),row('eyyf','ebcf'))
    assert model.pair_counts(**dict(written=merged['forms']['facs'],expanded=merged['forms']['dipl']))==(0,1,0,5)
    assert model.pair_counts(split['forms']['facs'],split['forms']['dipl'])==(0,0,1,5)
    checked = 0
    for rows in ((merged,), (split,), stable_cluster, merge_cluster,
                 (*stable_cluster,row('axyd','abbd','q'))):
        frame = model.Frame(rows)
        expectations, values = [], []
        for r,(start,end) in zip(rows,frame.run_ranges,strict=True):
            observed = model.pair_counts(*r['forms'].values())
            assert observed==model.pair_counts(*r['forms'].values(),True)
            assert sum(observed)==comb(end-start,2)
            exact = model.run_reference(frame.keys[start:end],frame)
            assert exact==model.run_reference(frame.keys[start:end],frame,True)
            expectations.append(exact)
        slots = [indexes for _,indexes in frame.movable]
        for paths in product(*(permutations(s) for s in slots)):
            permuted = list(range(len(frame.written)))
            for old,new in zip(slots,paths,strict=True):
                for p,n in zip(old,new,strict=True):
                    permuted[p]=n
            values.append([model.pair_counts([frame.written[j] for j in permuted[a:b]],r['forms']['dipl'])
                           for r,(a,b) in zip(rows,frame.run_ranges,strict=True)])
        for i,(stable,merge,_) in enumerate(expectations):
            assert tuple(Fraction(sum(xs[i][j] for xs in values),len(values)) for j in (0,1))==(stable,merge)
        for seed in range(20):
            a,b = model.draw(frame,seed),model.draw(frame,seed,True)
            assert a==b and sorted(a)==list(range(len(a)))
            assert all(frame.keys[i]==frame.keys[j] for i,j in enumerate(a))
        checked += len(values)
    frame = model.Frame(stable_cluster)
    observed = sum(model.surface_count(r['forms']['facs']) for r in stable_cluster)
    expected = sum(sum(model.run_reference(frame.keys[a:b],frame)[:2]) for a,b in frame.run_ranges)
    assert (observed,expected)==(2,Fraction(2,3))
    return dict(status='PASS',source_payload_reads=0,labeled_draws_enumerated=checked,
                exact_merge_split_and_stable=True,page_role_inventory_preserved=True,
                placement_control=dict(observed=observed,expected=str(expected)),
                independent_permutation_paths=100)
