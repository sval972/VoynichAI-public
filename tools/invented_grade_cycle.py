"""Pure construction and decision fixtures. No file, source, key or answer inputs."""
from collections import Counter
from itertools import combinations, permutations
from math import isfinite, log, perm

WIDTHS = (25,28,45,22,24)
VIEWS = ("IT","ZL")
LIMIT = log(20)


def observed(raw):
    if len(raw) != 144:
        raise ValueError("expected 144 raw positions")
    start = 0
    lines = []
    for width in WIDTHS:
        lines.append(tuple(raw[start:start+width]))
        start += width
    it = lines.copy()
    it[2] += it[2][-1:]
    it[4] = it[4][:-1]
    return {"IT":tuple(it), "ZL":tuple(lines)}


def events(lines):
    return tuple(h for line in lines for h in line[2:])


def transform(raw, cycle):
    translate = dict(zip(cycle,cycle[1:]+cycle[:1],strict=True))
    return tuple(translate.get(x,x) for x in raw)


def cycle_grade(raw):
    counts = Counter(events(observed(raw)["ZL"]))
    # Counter iterates in first occurrence order and Python sorting is stable.
    cycle = tuple(sorted(counts, key=counts.get, reverse=True)[:3])
    if len(cycle)<3:
        return None
    changed = transform(raw,cycle)
    return cycle, changed, change_counts(raw,changed)


def change_counts(raw, changed):
    before, after = observed(raw), observed(changed)
    return tuple(sum(a!=b for a,b in zip(events(before[v]),events(after[v]),strict=True)) for v in VIEWS)


def pair_list(raw, registry):
    if len(set(registry))!=len(registry) or len(registry)!=26 or not set(raw)<=set(registry):
        raise ValueError("invalid registry")
    counts = [Counter(events(lines)) for lines in observed(raw).values()]
    return {frozenset((a,b)) for a,b in combinations(registry,2)
            if all(c[a]+c[b]>=29 for c in counts)}


def active_completions(remaining, active):
    if not 0<=active<=remaining<=26: raise ValueError("invalid counts")
    size = perm(remaining,active)
    return size if size<=100000 else None


def compare_pairs(raw, registry, admitted_log_law):
    """Each view's prefix-fixed conditional law takes only its own five lines.

    None means the existing scorer could not finish. Keep missing sums visible.
    There is intentionally no argument for another passage or its comparisons.
    """
    base = {v:admitted_log_law(v,lines) for v,lines in observed(raw).items()}
    gaps = {}
    for pair in pair_list(raw,registry):
        alternative = observed(transform(raw,tuple(pair)))
        result = []
        for v in VIEWS:
            alt = admitted_log_law(v,alternative[v])
            result.append(base[v]-alt if base[v] is not None and alt is not None else float("nan"))
        gaps[pair] = tuple(result)
    return gaps


def decision(calls, raw, registry, baseline_margins, pair_gaps):
    """Inputs are the two existing admission calls and *this grade's* comparisons."""
    if len(calls)!=2 or None in calls or calls[0]!=calls[1]:
        return "admission refused or discordant"
    if len(baseline_margins)!=2 or any(len(m)!=4 or not all(map(isfinite,m)) for m in baseline_margins):
        return "incomplete"
    if any(min(m)<LIMIT for m in baseline_margins):
        return "baseline failed"
    pairs=pair_list(raw,registry)
    if not pairs: return "no eligible pair"
    if set(pair_gaps)!=pairs or any(len(g)!=2 or not all(map(isfinite,g)) for g in pair_gaps.values()):
        return "incomplete"
    return "certified" if all(min(g)>=LIMIT for g in pair_gaps.values()) else "exchange failed"


def fixtures():
    registry=tuple(range(26))
    raw=tuple((0,1,2,0,1,0,3,4)[i%8] for i in range(144))
    cycle,changed,counts=cycle_grade(raw)
    assert cycle==(0,1,4) and transform(changed,cycle[::-1])==raw and min(counts)>=29
    view=observed(tuple(range(144)))
    assert tuple(map(len,view["IT"]))==(25,28,46,22,23) and len(events(view["IT"]))==len(events(view["ZL"]))==134
    assert events(view["IT"]).count(97)==2 and 143 not in events(view["IT"])
    assert all(observed(changed)[v]==tuple(transform(line,cycle) for line in observed(raw)[v]) for v in VIEWS)
    assert any(a!=b for line,twin in zip(observed(raw)["ZL"],observed(changed)["ZL"]) for a,b in zip(line[:2],twin[:2]))
    assert all(transform(changed,p)!=raw for p in combinations(registry,2))
    for seq in (raw,changed):
        pairs=pair_list(seq,registry)
        for a,b in combinations(registry,2):
            alt=transform(seq,(a,b))
            qualified=min(change_counts(seq,alt))>=29
            assert qualified==(frozenset((a,b)) in pairs)
            assert change_counts(alt,seq)==change_counts(seq,alt)
            if qualified: assert frozenset((a,b)) in pair_list(alt,registry)
    # Select a grade where the eligible list really changes under rotation.
    asym=tuple(([0]*37+[1]*17+[2]*8+list(range(3,26))*4)[:144])
    _,alt,_=cycle_grade(asym)
    assert pair_list(asym,registry)!=pair_list(alt,registry)
    # Tie ranking uses forecast slots only, including ties for third.
    idx=events(view["ZL"])
    tied=[25]*144
    for i,h in zip(idx,([7,5,8,2]*33+[7,5]),strict=True): tied[i]=h
    assert cycle_grade(tied)[0]==(7,5,8)
    for order in permutations(range(3)):
        rename=dict(zip(range(3),order))
        relabel=lambda s: tuple(rename.get(h,h) for h in s)
        chosen,twin,n=cycle_grade(relabel(raw))
        assert chosen==relabel(cycle) and twin==relabel(changed) and n==counts
        assert pair_list(twin,relabel(registry))=={frozenset(relabel(tuple(p))) for p in pair_list(changed,registry)}
    spread=tuple(i%26 for i in range(144))
    assert not pair_list(spread,registry) and min(cycle_grade(spread)[2])<29
    assert cycle_grade((0,)*144) is None
    assert active_completions(5,0)==1 and active_completions(9,6)==60480 and active_completions(9,7) is None
    margins=((LIMIT,)*4,)*2
    gaps={p:(LIMIT,LIMIT) for p in pair_list(changed,registry)}
    check=lambda g: decision(("A","A"),changed,registry,margins,g)
    assert check(gaps)=="certified"
    p=next(iter(gaps))
    assert check({q:g for q,g in gaps.items() if q!=p})=="incomplete"
    assert check({**gaps,p:(float("nan"),LIMIT)})=="incomplete"
    assert check({**gaps,p:(0.,LIMIT)})=="exchange failed"
    assert decision(("A","B"),changed,registry,margins,gaps)=="admission refused or discordant"
    assert decision(("A","A"),changed,registry,((0.,)*4,)*2,gaps)=="baseline failed"
    assert decision(("A","A"),spread,registry,margins,{})=="no eligible pair"
    # A normalized invented law: probability 2/27 for repeating the sign two
    # positions back, 1/27 for each other sign. The first pair is supplied.
    # Establish the actual transcripts of calls, including their starts.
    offered = observed(changed)
    called = {v:Counter() for v in VIEWS}
    def toy(v,lines):
        called[v][lines] += 1
        return sum(log((1+(line[i]==line[i-2]))/27)
                   for line in lines for i in range(2,len(line)))
    computed = compare_pairs(changed,registry,toy)
    assert set(computed)==pair_list(changed,registry) and all(g==(0.,0.) for g in computed.values())
    for v in VIEWS:
        expected=Counter({offered[v]:1})
        for pair in computed:
            expected[tuple(transform(line,tuple(pair)) for line in offered[v])] += 1
        assert called[v]==expected
    assert observed(raw)["ZL"] not in called["ZL"]
    missing=compare_pairs(changed,registry,lambda v,lines: None if v=="IT" else toy(v,lines))
    assert check(missing)=="incomplete"
    print("Invented cycle, inverse, first-occurrence ties, view positions, reciprocal eligibility, cap and decision checks passed.")


if __name__=="__main__":
    fixtures()
