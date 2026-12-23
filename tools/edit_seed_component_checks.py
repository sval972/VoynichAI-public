"""Exhaustive owned edit and seed arithmetic controls."""

from itertools import combinations, product

from src.statistics import edit_seed_components as model


def distance(a,b):
    row = list(range(len(b)+1))
    for i,x in enumerate(a,1):
        other = [i]
        for j,y in enumerate(b,1):
            other.append(min(other[-1]+1,row[j]+1,row[j-1]+int(x!=y)))
        row = other
    return row[-1]


def min_seeds(nodes,links,supplied):
    rest = sorted(set(nodes)-supplied)
    for n in range(len(rest)+1):
        for seeds in combinations(rest,n):
            seen = supplied | set(seeds)
            while True:
                grows = {v for a,b in links for u,v in ((a,b),(b,a)) if u in seen}
                if grows<=seen:
                    break
                seen |= grows
            if seen==set(nodes):
                return n
    raise AssertionError('all observed forms can be seeds')


def qualify():
    strings = [t for n in range(1,5) for t in product('ab',repeat=n)]
    forms = {''.join(t):t for t in strings} | {'another reading':tuple('baa')}
    truth = {tuple(sorted((a,b))) for (a,x),(b,y) in combinations(forms.items(),2) if distance(x,y)<=1}
    assert truth==model.edges(forms)==model.edges(forms,True)
    nodes = 'abcde'
    possible = list(combinations(nodes,2))
    tested = 0
    for flags in product((False,True),repeat=len(possible)):
        links = {x for x,present in zip(possible,flags,strict=True) if present}
        a = model.components(nodes,links)
        assert a==model.components(nodes,links,True)
        for supplied in (set(),{'a','d'}):
            assert min_seeds(nodes,links,supplied)==sum(not supplied.intersection(c) for c in a)
            tested += 1
    rows = model.inventory([['a','b'],['c'],['d','e']],dict(a={'g1'},b={'g1'},c={'g2'},d={'g1'},e={'g2'}),{'b','d'})
    assert [r['unique_group'] for r in rows]==['g1','g2',None]
    assert [r['corroborated_words'] for r in rows]==[['b'],[],['d']]
    small = {'aaa':tuple('aaa'),'abb':tuple('abb')}
    linked = small | {'aab':tuple('aab')}
    assert len(model.components(small,model.edges(small)))==2
    assert len(model.components(linked,model.edges(linked)))==1
    return dict(status='PASS',source_payload_reads=0,edit_candidate_pairs=len(forms)*(len(forms)-1)//2,
                exhaustive_graph_and_stock_cases=tested,exact_canonical_equality=True,
                invisible_bridge_counterexample=True,independent_graph_replay=True)
