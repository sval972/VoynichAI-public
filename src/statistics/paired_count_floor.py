"""Exact relaxed count-error floor and feasible intact-line upper bound."""

from collections import Counter, defaultdict
from fractions import Fraction


def select_cell(rows,weights,mode,audit):
    choices = [tuple(sorted(set(r['counts']))) if mode=='RELAXED' else (r['counts'][mode],) for r in rows]
    if audit:
        c = {k:sum(w for xs,w in zip(choices,weights,strict=True) if k in xs)
             for k in sorted(set().union(*map(set,choices)))}
    else:
        c = Counter()
        for xs,w in zip(choices,weights,strict=True):
            for k in xs:
                c[k] += w
    k = min(c,key=lambda x:(-c[x],x))
    return k,sum(weights)-c[k]


def bound(rows,balanced,audit):
    per_group = Counter(r['group'] for r in rows)
    groups = len(per_group)
    cells = defaultdict(list)
    for r in rows:
        cells[r['key']].append(r)
    weights = lambda r: Fraction(1,groups*per_group[r['group']]) if balanced else Fraction(1,len(rows))
    total,table,maps = Fraction(),[],{name:{} for name in ('RELAXED',0,1)}
    conflicts = set()
    for key,rs in sorted(cells.items()):
        ws = [weights(r) for r in rs]
        best,kcost = select_cell(rs,ws,'RELAXED',audit)
        total += kcost
        maps['RELAXED'][key] = best
        for name in (0,1):
            maps[name][key] = select_cell(rs,ws,name,audit)[0]
        disjoint = {a['group'] for a in rs for b in rs
                    if a['group']!=b['group'] and set(a['counts']).isdisjoint(b['counts'])}
        conflicts.update(disjoint)
        if kcost>0:
            table.append(dict(key=key,events=len(rs),best_count=best,lower_cost=str(kcost),
                              disjoint_groups=sorted(disjoint)))
    candidates = []
    for name,d in maps.items():
        by_line = defaultdict(lambda:[Fraction(),Fraction()])
        for r in rows:
            for side,y in enumerate(r['counts']):
                if d[r['key']]!=y:
                    by_line[r['locus']][side] += weights(r)
        upper = sum((min(c) for c in by_line.values()),Fraction())
        assert upper>=total
        candidates.append(dict(rule=name,upper_exact=str(upper),
                               line_choices={k:int(c[1]<c[0]) for k,c in sorted(by_line.items())}))
    return dict(lower_exact=str(total),upper_exact=str(min(Fraction(x['upper_exact']) for x in candidates)),
                disjoint_conflict_groups=sorted(conflicts),cells=table,constructive_uppers=candidates,
                total_inputs=len(cells))
