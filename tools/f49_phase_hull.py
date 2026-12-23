"""All periods possible in the per-line hull of the two transcriptions."""
from itertools import combinations


def hull_periods(labels, bands):
    observed = [(i, label) for i, label in enumerate(labels) if label is not None]
    names = list(dict.fromkeys(label for _, label in observed))
    domain_floor = len(names)

    def bounds(i, j):
        return sum(a for a, _ in bands[i:j]), sum(b for _, b in bands[i:j])

    # Integer bands are contiguous; between adjacent observed positions each total
    # in its summed band can be realized independently of the other segments.
    edges = [(a, b, *bounds(i, j)) for (i, a), (j, b) in zip(observed, observed[1:])]
    repeats = [bounds(i, j) for (i, a), (j, b) in combinations(observed, 2) if a == b]
    if not repeats:
        raise ValueError("Cannot bound the period without repetitions")

    def fits(period):
        for low, high in repeats:
            if (low + period - 1) // period > high // period:
                return False
        neighbors = {s: [] for s in names}
        for a, b, low, high in edges:
            steps = {d % period for d in range(low, high + 1)}
            if a == b:
                if 0 not in steps:
                    return False
            else:
                neighbors[b].append((a, steps))
                neighbors[a].append((b, {(-d) % period for d in steps}))

        def complete(used):
            if len(used) == len(names):
                return True
            candidates = {}
            for s in names:
                if s in used:
                    continue
                values = set(range(period)) - set(used.values())
                for neighbor, offsets in neighbors[s]:
                    if neighbor in used:
                        values.intersection_update((used[neighbor] + delta) % period for delta in offsets)
                if not values:
                    return False
                candidates[s] = values
            s = min(candidates, key=lambda key: len(candidates[key]))
            return any(complete({**used, s: value}) for value in candidates[s])

        return complete({names[0]: 0})

    return [period for period in range(domain_floor, min(hi for _, hi in repeats) + 1) if fits(period)]
