"""Bounds on directed word inheritance between disjoint neighboring lines."""
from collections import Counter, defaultdict
from random import Random
import re

DRAWS = 511


def near(left, right):
    if len(left) > len(right):
        left, right = right, left
    if len(left) == len(right):
        return sum(a != b for a, b in zip(left, right)) <= 1
    if len(right) != len(left) + 1:
        return False
    first = next((i for i, c in enumerate(left) if c != right[i]), len(left))
    return left[first:] == right[first + 1:]


def forward(masks):
    # Bits mark target positions where the optimal prefix length increases.
    frontier = 0
    for mask in masks:
        union = frontier | mask
        frontier = union & ~(union - ((frontier << 1) | 1))
    return frontier.bit_count()


def direct(masks, n):
    dp = [0] * (n + 1)
    for mask in masks:
        prev = dp
        dp = [0]
        for j in range(n):
            dp.append(max(dp[-1], prev[j + 1], prev[j] + ((mask >> j) & 1)))
    return dp[-1]


def unrestricted(masks, n, audit):
    owners = {}
    def augment(i, visited):
        for j in range(n):
            if (masks[i] >> j) & 1 and j not in visited:
                visited.add(j)
                if j not in owners or augment(owners[j], visited):
                    owners[j] = i
                    return True
        return False
    for i in range(len(masks)):
        augment(i, set())
    if audit:
        # Alternating reachability gives a vertex cover of the same size.
        left = set(range(len(masks))) - set(owners.values())
        right = set()
        while True:
            adjacent = {j for i in left for j in range(n) if (masks[i] >> j) & 1}
            if adjacent <= right:
                break
            right.update(adjacent)
            left.update(owners[j] for j in adjacent)
        assert len(masks) - len(left) + len(right) == len(owners)
        assert len(set(owners.values())) == len(owners)
        assert all((masks[i] >> j) & 1 for j, i in owners.items())
    return len(owners)


def capacities(masks, n, audit):
    wildcard = (1 << n) - 1
    orders = dict(forward=masks, reverse=masks[::-1], generous=[wildcard, *masks])
    values = {key: forward(order) for key, order in orders.items()}
    if audit:
        assert all(values[key] == direct(order, n) for key, order in orders.items())
    values["any"] = unrestricted(masks, n, audit)
    values["any_generous"] = unrestricted([wildcard, *masks], n, audit)
    return values


def evaluate(book, audit, seed, draws=DRAWS):
    pages = defaultdict(dict)
    for (g, p, k), words in sorted(book.items()):
        match = re.fullmatch(re.escape(p) + r"\.([0-9]+)", k)
        if match and len(words) >= 4:
            number = int(match[1])
            assert number not in pages[g, p]
            pages[g, p][number] = words
    rows = {}
    rng = Random(seed)
    for (g, p), lines in sorted(pages.items()):
        for number, donor in sorted(lines.items()):
            if number % 2 == 0 or number + 1 not in lines:
                continue
            target = lines[number + 1]
            row = rows.setdefault(g, dict(counts=Counter(), null=[0]*draws, pairs=[]))
            counts = row["counts"]
            record = dict(page=p, donor=number, n=len(target))
            for name, match in (("exact", str.__eq__), ("edit", near)):
                masks = [sum(1 << j for j, y in enumerate(target) if match(x,y)) for x in donor]
                values = capacities(masks, len(target), audit)
                record[name] = values
                for key, value in values.items():
                    counts[name+"_"+key] += value
            buckets = defaultdict(list)
            for i, word in enumerate(donor[:-1]):
                buckets[len(word)].append(i)
            mobile = [indices for indices in buckets.values() if len({masks[i] for i in indices}) > 1]
            seen = {record["edit"]["forward"]}
            for index in range(draws):
                mixed = masks.copy()
                for indices in mobile:
                    items = [masks[i] for i in indices]
                    rng.shuffle(items)
                    for i, item in zip(indices, items):
                        mixed[i] = item
                value = forward(mixed)
                if audit and index == 0:
                    assert value == direct(mixed, len(target))
                seen.add(value)
                row["null"][index] += value
            counts["targets"] += len(target)
            counts["pairs"] += 1
            counts["informative"] += len(seen) > 1
            row["pairs"].append(record)
    if not rows:
        return dict(groups=0), rows
    def proportions(key):
        return [r["counts"][key]/r["counts"]["targets"] for r in rows.values()]
    def mean(values):
        return sum(values)/len(values)
    def omissions(values):
        if len(values) == 1:
            return values
        return [mean(values), *((sum(values)-x)/(len(values)-1) for x in values)]
    totals = sum((r["counts"] for r in rows.values()), Counter())
    observed = mean(proportions("edit_forward"))
    null = [mean([r["null"][i]/r["counts"]["targets"] for r in rows.values()]) for i in range(draws)]
    effects = [v-mean(r["null"])/r["counts"]["targets"] for v,r in zip(proportions("edit_forward"),rows.values())]
    ceiling = max(omissions(proportions("edit_generous")))
    low = min(omissions(effects))
    p = (1+sum(x >= observed-1e-12 for x in null))/(draws+1)
    return dict(groups=len(rows), totals=dict(totals),
                fractions={key:mean(proportions(key)) for key in totals if "_" in key},
                upper_omission=ceiling, mean_null=mean(null), gain=mean(effects),
                min_gain=low, upper_p=p,
                predominant_excluded=len(rows)>=12 and totals["targets"]>=150 and ceiling<.5,
                order_supported=len(rows)>=12 and totals["informative"]>=40 and low>.02 and p<=.025), rows
