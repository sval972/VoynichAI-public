"""Assess a redundant edge alphabet using unordered native margins only."""
from collections import Counter
from functools import lru_cache
from math import comb, factorial, prod
import json
from tools.f58_column_opportunity import units
from tools.f49_tally import connect, MANIFEST


def null_histogram(left_counts, right_counts):
    """Count terminal arrangements by held hits against each group's first symbol."""
    @lru_cache(None)
    def visit(group, available):
        if group == len(left_counts):
            return Counter({0: 1})
        n = left_counts[group]
        hist = Counter()
        for first, count in enumerate(available):
            if count == 0:
                continue
            remaining = list(available)
            remaining[first] -= 1

            def allocate(j, pending, ways, hits):
                if j == len(remaining):
                    if pending == 0:
                        for extra, weight in visit(group + 1, tuple(remaining)).items():
                            hist[hits + extra] += ways * weight
                    return
                cap = remaining[j]
                for take in range(min(cap, pending) + 1):
                    remaining[j] = cap - take
                    allocate(j + 1, pending - take, ways * comb(pending, take),
                             hits + (take if j == first else 0))
                remaining[j] = cap
            allocate(0, n - 1, 1, 0)
        return hist
    if sum(left_counts) != sum(right_counts):
        raise ValueError("Unequal margins")
    result = visit(0, tuple(right_counts))
    expected = factorial(sum(right_counts)) // prod(factorial(n) for n in right_counts)
    if sum(result.values()) != expected:
        raise ValueError("Arrangement count changed")
    return result


def near_perfect_count(left_counts, right_counts, misses):
    """Exact tail for zero or one failed held prediction, including singleton positions."""
    if misses not in (0,1) or sum(left_counts) != sum(right_counts):
        raise ValueError("Requires equal margins and zero or one allowed miss")
    groups = sorted((n for n in left_counts if n > 1), reverse=True)

    @lru_cache(None)
    def count(i, available, remaining):
        if i == len(groups):
            return factorial(sum(available)) // prod(factorial(n) for n in available)
        n = groups[i]
        total = 0
        for first, cap in enumerate(available):
            after = list(available)
            if cap >= n:
                after[first] -= n
                total += count(i+1, tuple(sorted(after,reverse=True)), remaining)
                after[first] += n
            if remaining and cap >= n-1:
                after[first] -= n-1
                for other, room in enumerate(after):
                    if other == first or not room:
                        continue
                    after[other] -= 1
                    total += (n-1) * count(i+1, tuple(sorted(after,reverse=True)), 0)
                    after[other] += 1
        return total
    return count(0, tuple(sorted(right_counts,reverse=True)), misses)


def margins():
    scope = json.loads(MANIFEST.read_bytes())["f58"]
    if scope["split"] != "train" or "f58r" not in scope["pages"]:
        raise ValueError("Expected development leaf f58r")
    starts, ends = {}, {}
    with connect() as db:
        for source, raw in db.execute("""SELECT source_id,record_json FROM loci
                WHERE folio_group='f58' AND split='train' AND page='f58r' AND locus_type='P0'
                AND source_id IN ('IT','ZL') AND json_extract(record_json,'$.effective_variables.H')='3'
                AND CAST(json_extract(record_json,'$.locus_number') AS INTEGER) BETWEEN 26 AND 41"""):
            record = json.loads(raw)
            n = int(record["locus_number"])
            if record["invalid_locus"] or not record["segments"]:
                continue
            first = units(record["segments"][0])
            last = units(record["segments"][-1])
            if first:
                starts.setdefault(n, {})[source] = first[0]
            if last:
                ends.setdefault(n, {})[source] = last[-1]
    def agreed(column):
        return {n: pair["IT"] for n,pair in column.items()
                if set(pair) == {"IT","ZL"} and pair["IT"] == pair["ZL"]}
    starts, ends = agreed(starts), agreed(ends)
    result = {}
    for orientation in ("forward","reverse"):
        right = ends if orientation == "forward" else {67-n: value for n,value in ends.items()}
        overlap = starts.keys() & right.keys()
        result[orientation] = (sorted(Counter(starts[n] for n in overlap).values()),
                               sorted(Counter(right[n] for n in overlap).values()))
    return result


if __name__ == "__main__":
    for orientation,(starts, ends) in margins().items():
        hist = null_histogram(starts, ends)
        print(json.dumps(dict(direction=orientation,first=starts,last=ends,held=sum(starts)-len(starts),
                              exact_null=sorted(hist.items()),
                              at_least_seven=sum(v for k,v in hist.items() if k>=7)/sum(hist.values()))))
