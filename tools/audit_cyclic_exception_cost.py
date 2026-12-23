"""Small, exhaustive independent checker for occurrence exceptions.

No data access. Input is a list of strings, one per phase-reset stretch. A
charged deletion ignores an occurrence without changing the phase. Unclaimed
signs are freely ignored, never counted toward the required retained mass.
"""

from itertools import combinations, permutations, product


class EnumerationLimit(Exception):
    """No optimum is reported when a finite enumeration is interrupted."""


def _partitions(items):
    if not items:
        yield ()
        return
    first, *rest = items
    for partition in _partitions(rest):
        yield ((first,), *partition)
        for i, group in enumerate(partition):
            yield (*partition[:i], (first, *group), *partition[i + 1:])


def _orders(group, invisible):
    if len(group) == 1:
        if invisible:
            yield (*group, None)
        return
    # Fix the first name solely to remove rotations. Both orientations survive.
    for tail in permutations(group[1:]):
        yield (group[0], *tail)


def _phase(word, order):
    if not word:
        return None
    first = order.index(word[0])
    if all(ch == order[(first + j) % len(order)] for j, ch in enumerate(word)):
        return first
    return -1


def verify_construction(stretches, result, *, invisible=True, required=None):
    """Return independently recounted cost and mass, or reject the witness."""
    n = sum(map(len, stretches))
    goal = (n + 1) // 2 if required is None else required
    alphabet = set("".join(stretches))
    if any(type(result[key]) is not int for key in ("original_n", "required", "cost", "retained")):
        raise ValueError("counts must be integers")
    if result["original_n"] != n or result["required"] != goal:
        raise ValueError("wrong original denominator or target")
    dropped = set()
    for position in result["deleted"]:
        i, j = position
        if (type(i) is not int or type(j) is not int or not 0 <= i < len(stretches)
                or not 0 <= j < len(stretches[i]) or (i, j) in dropped):
            raise ValueError("invalid deletion address")
        dropped.add((i, j))
    used = set()
    kept = 0
    for cycle in result["cycles"]:
        order = cycle["order"]
        chars = {c for c in order if c is not None}
        if (len(order) < 2 or len(set(order)) != len(order) or not chars or not chars <= alphabet
                or used & chars or (None in order and not invisible)):
            raise ValueError("invalid overlapping or unknown class")
        used.update(chars)
        phases = []
        for i, row in enumerate(stretches):
            word = [s for j, s in enumerate(row) if s in chars and (i, j) not in dropped]
            ph = _phase(word, order)
            if ph == -1:
                raise ValueError("reported cycle fails on undeleted occurrences")
            phases.append(ph)
            kept += len(word)
        if (any(p is not None and type(p) is not int for p in cycle["phase"])
                or phases != cycle["phase"]):
            raise ValueError("incorrect phase or stretch index")
    if any(stretches[i][j] not in used for i, j in dropped):
        raise ValueError("deleting a free sign is redundant")
    if len(dropped) != result["cost"] or kept < goal or kept != result["retained"]:
        raise ValueError("false cost or insufficient retained original mass")
    return len(dropped), kept


def exhaustive_cost(stretches, *, invisible=True, required=None, max_checks=2_000_000):
    """Minimum charged exceptions, or cost=None on a proved infeasible target.

    For a fixed ordered class, independently enumerate deletion subsets on
    every stretch. Keeping the longest legal projection increases cover mass
    and simultaneously minimizes the deletion cost. The best order for that
    class therefore dominates every shorter alternative. Enumerate all full
    set partitions (including classes larger than three) and both selecting
    and leaving free each block. Private absent members are needed only for
    singleton visible classes: removing an absent member of a larger class
    preserves the cyclically ordered visible projection.
    """
    if not isinstance(stretches, (list, tuple)) or not all(isinstance(r, str) for r in stretches):
        raise ValueError("expected separate stretch strings")
    n = sum(map(len, stretches))
    goal = (n + 1) // 2 if required is None else required
    if type(goal) is not int or not 0 <= goal <= n:
        raise ValueError("target must be a count within the original denominator")
    alphabet = sorted(set("".join(stretches)))
    checks = 0
    best = None
    blocks = {}

    def tick():
        nonlocal checks
        if checks >= max_checks:
            raise EnumerationLimit("exhaustive checker resource limit")
        checks += 1

    def block_solution(group):
        if group in blocks:
            return blocks[group]
        solution = None
        members = set(group)
        for order in _orders(group, invisible):
            phases, deletions = [], []
            mass = 0
            for i, row in enumerate(stretches):
                trace = [j for j, ch in enumerate(row) if ch in members]
                # Enumerate individual original offsets. Identical signs may
                # have different effects when one occurrence is deleted.
                for d in range(len(trace) + 1):
                    found = False
                    for skip in combinations(trace, d):
                        tick()
                        omitted = set(skip)
                        word = [row[j] for j in trace if j not in omitted]
                        ph = _phase(word, order)
                        if ph != -1:
                            phases.append(ph)
                            deletions.extend((i, j) for j in skip)
                            mass += len(word)
                            found = True
                            break
                    if found:
                        break
            if solution is None or len(deletions) < len(solution[1]):
                solution = ({"order": list(order), "phase": phases}, deletions, mass)
        blocks[group] = solution
        return solution

    for partition in _partitions(alphabet):
        opts = [option for group in partition if (option := block_solution(group)) is not None]
        for k in range(len(opts) + 1):
            for selected in combinations(opts, k):
                tick()
                retained = sum(item[2] for item in selected)
                cost = sum(len(item[1]) for item in selected)
                if retained < goal or (best is not None and (cost, -retained) >= best[0]):
                    continue
                best = ((cost, -retained), selected)
    result = {"original_n": n, "required": goal, "cost": None, "checks": checks}
    if best is not None:
        (cost, negmass), selected = best
        result.update(cost=cost, retained=-negmass, cycles=[item[0] for item in selected],
                      deleted=sorted(pos for item in selected for pos in item[1]))
        verify_construction(stretches, result, invisible=invisible, required=goal)
    return result


def _global_deletions(stretches, invisible, goal):
    """Separate tiny checker: delete globally *first*, enumerate all cycles after.

    Direct substring membership of the repeated ordered circle checks complete
    projections instead of replaying a phase or optimizing per class.
    """
    alphabet = sorted(set("".join(stretches)))
    coords = [(i, j) for i, r in enumerate(stretches) for j in range(len(r))]
    for cost in range(len(coords) - goal + 1):
        for skipped in combinations(coords, cost):
            deleted = set(skipped)
            kept = [[c for j, c in enumerate(row) if (i, j) not in deleted]
                    for i, row in enumerate(stretches)]
            for partition in _partitions(alphabet):
                mass = 0
                for group in partition:
                    projected = [tuple(c for c in row if c in group) for row in kept]
                    for order in _orders(group, invisible):
                        fits = True
                        for word in projected:
                            ring = order * (2 + len(word) // len(order))
                            if not any(word == ring[i:i + len(word)] for i in range(len(order))):
                                fits = False
                                break
                        if fits:
                            mass += sum(map(len, projected))
                            break
                if mass >= goal:
                    return cost
    return None


def synthetic():
    cases = [
        ("reset", ["ab", "ba"], None, False, 0),
        ("phase is not reset by deletion", ["abbbab"], 5, False, None),
        ("planted repeat of active sign", ["abccabc"], 6, False, 1),
        ("copied nonalternating fragment", ["aabbaabb"], None, False, 4),
        ("indivisible denominator", ["aaaaa"], None, True, None),
        ("private member after repetition", ["aa", "aa"], None, True, 2),
        ("distinct active classes", ["abcdeabcde"], 10, False, 0),
        ("cost-free unclaimed insertion", ["abzab"], 4, False, 0),
        ("unused third sign", ["abacba"], 5, False, 0),
        ("odd denominator", ["aa", "aa", "a"], None, True, 2),
        ("empty", ["", ""], None, False, 0),
    ]
    for label, rows, required, private, expected in cases:
        result = exhaustive_cost(rows, invisible=private, required=required)
        reference = _global_deletions(rows, private, result["required"])
        assert result["cost"] == reference == expected, (label, result, reference, expected)
        print(f"{label}: N={result['original_n']}, retained target={result['required']}, cost={expected}")
    # Move the external stretch boundary without changing any underlying signs.
    for raw in product("ab", repeat=5):
        for split in (0, 2):
            rows = ["".join(raw[:split]), "".join(raw[split:])]
            for private in (False, True):
                for required in (2, 3, 4):
                    got = exhaustive_cost(rows, invisible=private, required=required)["cost"]
                    assert got == _global_deletions(rows, private, required)
    good = exhaustive_cost(["aabbaabb"], invisible=False)
    for bad in ({**good, "retained": 8}, {**good, "deleted": good["deleted"] * 2},
                {**good, "original_n": 4}, {**good, "cycles": good["cycles"] * 2}):
        try:
            verify_construction(["aabbaabb"], bad, invisible=False)
        except ValueError:
            continue
        raise AssertionError("false mass, positions or duplicated class accepted")
    try:
        exhaustive_cost(["abac"], max_checks=0)
    except EnumerationLimit:
        pass
    else:
        raise AssertionError("resource exhaustion cannot be a proof of infeasibility")
    print("384 additional exhaustive comparisons passed.")


if __name__ == "__main__":
    synthetic()
