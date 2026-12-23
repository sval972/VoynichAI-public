"""Independent finite capacity bounds for exact cycles with free stretch phases.

Takes in-memory strings only. Running this module exercises synthetic examples.
An observed class with k >= 2 members can be partitioned into pairs and, for
odd k, one triple. Restricting the original cycle to any such subset yields
another cycle on the subset. This preserves all covered occurrences. A class
with one visible member and an unobserved partner requires that visible member
at most once per stretch. Each None in a construction is a private partner.
"""

from collections import Counter
from itertools import combinations, permutations, product
from time import monotonic


class CapacityLimit(Exception):
    """A registered resource limit, never a proof that a packing is optimal."""


def _phases(stretches, order):
    """Return start indices, or raise if the stated rotation breaks anywhere."""
    where = {s: i for i, s in enumerate(order) if s is not None}
    phases = []
    size = len(order)
    for segment in stretches:
        projected = [where[s] for s in segment if s in where]
        if not projected:
            phases.append(None)
            continue
        start = projected[0]
        if any(index != (start + j) % size for j, index in enumerate(projected)):
            raise ValueError("order breaks inside at least one supplied stretch")
        phases.append(start)
    return phases


def verify_witness(stretches, cycles, *, invisible=False):
    """Check orders, supplied phase vectors, disjointness and occurrence mass."""
    freq = Counter(s for row in stretches for s in row)
    used = set()
    for cycle in cycles:
        order = cycle["order"]
        if not isinstance(order, (list, tuple)) or len(order) < 2:
            raise ValueError("a cycle needs at least two distinct members")
        chars = [s for s in order if s is not None]
        if (len(chars) != len(order) and not invisible) or not chars:
            raise ValueError("unexpected invisible class or member")
        if len(chars) < len(order) - 1:
            raise ValueError("only one private invisible partner per class supported")
        if not all(isinstance(s, str) and len(s) == 1 and s in freq for s in chars):
            raise ValueError("invalid visible sign or off-inventory class member")
        if len(set(chars)) != len(chars) or used.intersection(chars):
            raise ValueError("repeated member or overlapping cycles")
        phases = cycle["phase"]
        if (not isinstance(phases, (list, tuple)) or
                any(p is not None and type(p) is not int for p in phases) or
                list(phases) != _phases(stretches, order)):
            raise ValueError("invalid phase vector")
        transitions = sum(freq[s] for s in chars) - sum(p is not None for p in phases)
        if type(cycle["projected_transitions"]) is not int or cycle["projected_transitions"] != transitions:
            raise ValueError("invalid count of projected transitions")
        used.update(chars)
    return sum(freq[s] for s in used)


def audit_capacity(stretches, *, invisible=False, seconds=120, max_states=500_000):
    """Enumerate feasible cycles and independently bound a maximum packing.

    If enumeration runs out of time, the last complete inventory-wide upper
    bound applies. After full enumeration, sign mass in at least one valid
    class bounds the answer. Achieving any such ceiling proves optimality.
    The search recursively drops the pivot sign or uses each candidate class
    containing it. Memoized exact solutions cover smaller available subsets.
    """
    if not isinstance(stretches, (tuple, list)) or not all(isinstance(s, str) for s in stretches):
        raise ValueError("expected one string per independently reset stretch")
    deadline = monotonic() + seconds
    counts = Counter(s for row in stretches for s in row)
    symbols = sorted(counts)
    pos = {s: i for i, s in enumerate(symbols)}
    all_mass = sum(counts.values())
    upper = all_mass
    opportunities = {}
    states = 0
    reason = "exact"

    def check_time():
        if monotonic() >= deadline:
            raise CapacityLimit("time cap")

    def compatible(order):
        # Stop on the first mismatch. No rotations are chosen from other rows.
        where = {c: i for i, c in enumerate(order)}
        for ri, row in enumerate(stretches):
            if ri % 32 == 0:
                check_time()
            step = None
            for ch in row:
                i = where.get(ch)
                if i is None:
                    continue
                if step is not None and i != step:
                    return False
                step = (i + 1) % len(order)
        return True

    def admit(order):
        mask = sum(1 << pos[s] for s in order if s is not None)
        weight = sum(counts[s] for s in order if s is not None)
        opportunities[mask] = (weight, tuple(order))

    # A feasible lower bound is maintained on a separate greedy traversal.
    # Completing an exact DP state can subsequently improve the witness.
    def greedy():
        covered = 0
        chosen = []
        for mask, _ in sorted(opportunities.items(), key=lambda t: (-t[1][0], t[0])):
            if not (covered & mask):
                covered |= mask
                chosen.append(mask)
        return chosen

    chosen = []
    pairs = set()
    allowed = set()
    try:
        if invisible:
            for s in symbols:
                check_time()
                if compatible((s, None)):
                    admit((s, None))
                    allowed.add(s)
        for a, b in combinations(symbols, 2):
            check_time()
            if compatible((a, b)):
                pairs.add((a, b))
                allowed.update((a, b))
                admit((a, b))
        # Any triple projects to three valid pairs. Signs absent from this set
        # cannot be covered even if there are valid orders still to enumerate.
        upper = sum(counts[s] for s in allowed)
        for a, b, c in combinations(sorted(allowed), 3):
            check_time()
            if (a, b) in pairs and (b, c) in pairs and (a, c) in pairs:
                if compatible((a, b, c)):
                    admit((a, b, c))
                elif compatible((a, c, b)):
                    admit((a, c, b))
        chosen = greedy()
        lower = sum(opportunities[m][0] for m in chosen)
        if lower < upper:
            choices = {pos[s]: [] for s in allowed}
            available = sum(1 << p for p in choices)
            for mask, (weight, order) in opportunities.items():
                for s in order:
                    if s is not None:
                        choices[pos[s]].append((mask, weight))
            for options in choices.values():
                options.sort(key=lambda op: (-op[1], op[0]))
            memo = {0: (0, 0)}

            def best(available):
                nonlocal states
                if available in memo:
                    return memo[available][0]
                check_time()
                if states >= max_states:
                    raise CapacityLimit("state cap")
                states += 1
                bit = available & -available
                options = choices[bit.bit_length() - 1]
                incumbent, picked = best(available ^ bit), 0
                for mask, weight in options:
                    if mask & available != mask:
                        continue
                    value = weight + best(available ^ mask)
                    if value > incumbent:
                        incumbent, picked = value, mask
                memo[available] = (incumbent, picked)
                return incumbent

            optimum = best(available)
            chosen = []
            while available:
                pick = memo[available][1]
                if pick:
                    chosen.append(pick)
                    available ^= pick
                else:
                    available &= available - 1
            upper = optimum
    except CapacityLimit as stop:
        reason = str(stop)
        chosen = greedy()
    cycles = []
    for m in chosen:
        weight, order = opportunities[m]
        phases = _phases(stretches, order)
        cycles.append({
            "order": list(order), "phase": phases,
            "projected_transitions": weight - sum(p is not None for p in phases),
        })
    lower = verify_witness(stretches, cycles, invisible=invisible)
    if lower > upper or (reason == "exact" and lower != upper):
        raise RuntimeError("inconsistent upper bound or recovered construction")
    return {
        "lower": lower, "upper": upper, "states": states, "exit": reason, "cycles": cycles,
        "observed_mass": all_mass, "inventory_size": len(symbols),
    }


def exhaustive_tiny(stretches, invisible=False):
    """All full partitions of arbitrary class sizes and all within-class orders.

    A singleton can remain free. This verifier tests literal windows of an
    infinitely repeated class order without using the optimized modulo check.
    """
    counts = Counter("".join(stretches))
    if len(counts) > 7:
        raise ValueError("the unrestricted partition checker is for small fixtures")

    def partitions(seq):
        if not seq:
            yield ()
            return
        first, *tail = seq
        for parts in partitions(tail):
            yield ((first,), *parts)
            for i, block in enumerate(parts):
                yield (*parts[:i], (first, *block), *parts[i + 1:])

    def works(block):
        use = set(block)
        if len(block) == 1:
            return invisible and all(row.count(block[0]) <= 1 for row in stretches)
        observations = ["".join(c for c in row if c in use) for row in stretches]
        return any(
            all(proj in "".join(order) * (len(proj) // len(block) + 2)
                for proj in observations)
            for order in permutations(block)
        )

    valid = {}
    optimum = 0
    for groups in partitions(sorted(counts)):
        mass = 0
        for block in groups:
            if block not in valid:
                valid[block] = works(block)
            if valid[block]:
                mass += sum(counts[c] for c in block)
        optimum = max(optimum, mass)
    return optimum


def verify_interval(stretches, cycles, lower, upper, *, invisible=False,
                    seconds=120, max_states=500_000):
    """Recalculate an upper bound without referencing the producer's search.

    An independently weaker ceiling leaves that assertion pending unless the
    claimed ceiling is already contradicted by our feasible construction.
    """
    if type(lower) is not int or type(upper) is not int or not 0 <= lower <= upper:
        raise ValueError("invalid claimed mass interval")
    if verify_witness(stretches, cycles, invisible=invisible) != lower:
        raise ValueError("construction has a different occurrence mass")
    replay = audit_capacity(stretches, invisible=invisible, seconds=seconds, max_states=max_states)
    if lower > replay["upper"] or upper < replay["lower"]:
        raise ValueError("reported bounds contradict the independent replay")
    return {"upper_verified": replay["upper"] <= upper, "replay": replay}


def synthetic():
    cases = [
        (["AABA"], False, 0),
        (["BA", "AB"], False, 4),  # Carrying the phase over the break would fail.
        (["BAAB"], False, 0),
        (["BCABCA", "CABC"], False, 10),
        (["A", "B", "C"], False, 3),
        (["X"], False, 0),
        (["X"], True, 1),
        (["XXX"], True, 0),
        (["abc", "acb"], False, 4),  # All three pairs pass, neither triple order does.
        (["abc", "acb"], True, 6),
        (["ABCDABCD", "DC"], False, 10),
        (["ABCDEABCDE"], False, 10),
        (["ABCDEFABCDEF"], False, 12),
        (["xyyx", "xyyx"], False, 0),
        ([], True, 0),
    ]
    for rows, private, expected in cases:
        result = audit_capacity(rows, invisible=private)
        assert expected == exhaustive_tiny(rows, private) == result["lower"] == result["upper"]
    short = ["".join(seq) for seq in product("abc", repeat=3)]
    for x in short:
        for y in short:
            for private in (False, True):
                r = audit_capacity([x, y], invisible=private)
                assert r["lower"] == r["upper"] == exhaustive_tiny([x, y], private)
    incomplete = audit_capacity(["abc", "acb"], max_states=0)
    assert incomplete["exit"] == "state cap" and (incomplete["lower"], incomplete["upper"]) == (4, 6)
    interrupted = audit_capacity(["abc", "cba"], seconds=0)
    assert interrupted["exit"] == "time cap" and interrupted["lower"] == 0 and interrupted["upper"] == 6
    assert verify_interval(["abc", "acb"], incomplete["cycles"], 4, 4)["upper_verified"]
    assert not verify_interval(["abc", "acb"], incomplete["cycles"], 4, 4, max_states=0)["upper_verified"]
    valid = {"order": ["c", "a", "b"], "phase": [1, None, 2], "projected_transitions": 5}
    assert verify_witness(["abc", "", "bcab"], [valid]) == 7
    for bad in ([valid, valid], [{**valid, "phase": [True, None, 2]}],
                [{**valid, "projected_transitions": 4}],
                [{**valid, "order": ["a", "b", "c"]}], [{**valid, "order": ["a", "b", "z"]}]):
        try:
            verify_witness(["abc", "", "bcab"], bad)
        except ValueError:
            continue
        raise AssertionError("invalid witness accepted")
    print("Cyclic-capacity constructions, arbitrary-size partitions and cap fixtures passed.")


if __name__ == "__main__":
    synthetic()
