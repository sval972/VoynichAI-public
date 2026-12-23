"""Certified exceptions to width and terminal-word explanations of marked breaks."""
from collections import Counter, defaultdict
from itertools import product


def difference(marked, ordinary, bounded):
    delta = marked.copy()
    delta.subtract(ordinary)
    if bounded:
        return sum(n if n > 0 else 4*n for n in delta.values()) >= 0
    return all(n >= 0 for n in delta.values())


def matching(edges, audit):
    # An augmenting path increases a bipartite matching by one. An equally
    # large vertex cover independently proves that no larger packing exists.
    rights = {}
    def augment(left, seen):
        for right in sorted(edges[left], reverse=audit):
            if right in seen:
                continue
            seen.add(right)
            if right not in rights or augment(rights[right], seen):
                rights[right] = left
                return True
        return False
    for left in sorted(edges, reverse=audit):
        augment(left, set())
    matched_left = set(rights.values())
    reach = set(edges) - matched_left
    rreach = set()
    stack = list(reach)
    while stack:
        left = stack.pop()
        for right in edges[left]:
            if rights.get(right) == left or right in rreach:
                continue
            rreach.add(right)
            if right in rights and rights[right] not in reach:
                reach.add(rights[right])
                stack.append(rights[right])
    cover_left = set(edges)-reach
    assert len(cover_left)+len(rreach) == len(rights)
    assert all(left in cover_left or right in rreach for left in edges for right in edges[left])
    return sorted((l,r) for r,l in rights.items())


def cutoff_misses(rows):
    lengths = [(sum(vec.values()), marked) for _,marked,vec,_ in rows]
    return min(sum((w <= threshold) != marked for w,marked in lengths) for threshold in {-1,*[w for w,_ in lengths]})


def evaluate_page(rows, audit):
    yes = [r for r in rows if r[1]]
    no = [r for r in rows if not r[1]]
    by_word = defaultdict(list)
    for r in rows:
        by_word[r[3]].append(r)
    terminal = sum(min(sum(r[1] for r in rs), sum(not r[1] for r in rs)) for rs in by_word.values())
    out = dict(marked=len(yes), ordinary=len(no), minority=min(len(yes),len(no)), terminal=terminal,
               equal_width_misses=cutoff_misses(rows), conditional_equal_misses=sum(cutoff_misses(v) for v in by_word.values()))
    lengths = {r[0]:sum(r[2].values()) for r in rows}
    def or_cost(threshold):
        short_errors = sum(not r[1] for r in rows if lengths[r[0]] <= threshold)
        long_errors = 0
        for rs in by_word.values():
            longer = [r[1] for r in rs if lengths[r[0]] > threshold]
            long_errors += min(sum(longer), len(longer)-sum(longer))
        return short_errors + long_errors
    out["or_misses"] = min(or_cost(t) for t in {-1,*lengths.values()})
    assert out["conditional_equal_misses"] <= out["or_misses"] <= min(out["terminal"],out["equal_width_misses"])
    certificates = {}
    for name,bounded,same_word in (("free",False,False),("four",True,False),("conditional_free",False,True),("conditional_four",True,True)):
        edges = {r[0]:set() for r in yes}
        for (left,_,a,first), (right,_,b,second) in product(yes,no):
            if same_word and first != second:
                continue
            if audit:
                keys = set(a)|set(b)
                weights = {k:(1 if a[k]>=b[k] else 4) for k in keys}
                dominates = (sum(weights[k]*a[k] for k in keys) >= sum(weights[k]*b[k] for k in keys)
                             if bounded else all(a[k] >= b[k] for k in keys))
            else:
                dominates = difference(a,b,bounded)
            if dominates:
                edges[left].add(right)
        match = matching(edges, audit)
        out[name] = len(match)
        certificates[name] = match
    assert out["free"] <= out["four"] <= out["equal_width_misses"] <= out["minority"]
    assert out["conditional_free"] <= out["conditional_four"] <= out["conditional_equal_misses"] <= min(terminal,out["equal_width_misses"])
    return out, certificates


def summarize(pages):
    groups = defaultdict(Counter)
    for (group,_), values in pages.items():
        if values["minority"]:
            groups[group].update(values)
    total = sum(groups.values(),Counter())
    summary = dict(groups=len(groups), pages=sum(v["minority"]>0 for v in pages.values()), totals=dict(total), rules={})
    for kind,lo,hi in (("WIDTH_FREE","free","equal_width_misses"),("WIDTH_4","four","equal_width_misses"),
                       ("WORD","terminal","terminal"),("JOINT_FREE","conditional_free","conditional_equal_misses"),
                       ("JOINT_4","conditional_four","conditional_equal_misses"),
                       ("OR_FREE","conditional_free","or_misses"),("OR_4","conditional_four","or_misses")):
        enough = len(groups)>=8 and total["marked"]>=25 and total["ordinary"]>=25
        ratios = [(v[lo]/v["minority"],v[hi]/v["minority"]) for v in [total,*[total-g for g in groups.values()]] if v["minority"]]
        force = sum(g[lo]>0 for g in groups.values())
        status = ("UNASSESSABLE" if not enough else "EXCLUDED_AT_5PCT" if force>=8 and min(x for x,_ in ratios)>.05
                  else "CONSTRUCTED_AT_5PCT" if max(y for _,y in ratios)<=.05 else "OPEN")
        summary["rules"][kind] = dict(floor=total[lo], achieved=total[hi], forcing_groups=force,
                                       weakest_floor=min((x for x,_ in ratios),default=None),
                                       highest_achieved=max((y for _,y in ratios),default=None),status=status)
    return summary
