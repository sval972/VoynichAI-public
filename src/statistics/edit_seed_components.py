"""Minimum roots for copy/edit graphs of completely observed donor types."""

from collections import defaultdict
from itertools import combinations, product


def adjacent(a,b):
    """Independent edit-at-most-one test on opaque units, including equality."""
    if len(a)>len(b):
        a,b = b,a
    if len(a)==len(b):
        errors = 0
        for x,y in zip(a,b,strict=True):
            errors += x!=y
            if errors>1:
                return False
        return True
    if len(b)-len(a)!=1:
        return False
    for i,x in enumerate(a):
        if x!=b[i]:
            return a[i:]==b[i+1:]
    return True


def edges(forms,audit=False,budget=lambda:None,cap=1_000_000):
    """Build exact undirected literal-node edges in one unit convention."""
    out = set()
    if audit:
        lengths = defaultdict(list)
        for name,units in sorted(forms.items()):
            lengths[len(units)].append((name,units))
        for n,group in sorted(lengths.items()):
            budget()
            for pairs in (combinations(group,2),product(group,lengths.get(n+1,()))):
                for (a,x),(b,y) in pairs:
                    if adjacent(x,y):
                        out.add(tuple(sorted((a,b))))
            assert len(out)<=cap
    else:
        equal,deleted = defaultdict(list),defaultdict(list)
        for name,units in sorted(forms.items()):
            budget()
            equal[units].append(name)
            for i in range(len(units)):
                shorter = units[:i]+units[i+1:]
                deleted[i,shorter].append(name)
        for names in equal.values():
            out.update(combinations(names,2))
            assert len(out)<=cap
        for (_,shorter),names in deleted.items():
            out.update(combinations(names,2))
            out.update(tuple(sorted((a,b))) for a,b in product(names,equal.get(shorter,())))
            assert len(out)<=cap
    assert all(a<b for a,b in out)
    return out


def components(nodes,edges,audit=False):
    if audit:
        links = {n:set() for n in nodes}
        for a,b in edges:
            links[a].add(b)
            links[b].add(a)
        unseen = set(nodes)
        groups = []
        for n in sorted(nodes):
            if n not in unseen:
                continue
            todo,group = [n],[n]
            unseen.remove(n)
            while todo:
                for v in links[todo.pop()] & unseen:
                    unseen.remove(v)
                    todo.append(v)
                    group.append(v)
            groups.append(sorted(group))
        return groups
    parent = {n:n for n in nodes}

    def root(x):
        while parent[x]!=x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a,b in sorted(edges):
        x,y = sorted((root(a),root(b)))
        parent[y] = x
    groups = defaultdict(list)
    for n in sorted(nodes):
        groups[root(n)].append(n)
    return list(groups.values())


def inventory(components,groups,corroborated):
    rows = []
    for component in components:
        present = set().union(*(groups[w] for w in component))
        agree = [w for w in component if w in corroborated]
        rows.append(dict(words=component,groups=sorted(present),corroborated_words=agree,
                         unique_group=next(iter(present)) if len(present)==1 else None))
    return rows
