"""Independent E2392 certificate checks. No file, corpus or optimizer access."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import pairwise


def require(ok, message):
    if not ok:
        raise ValueError(message)


def cutset(cuts, size):
    require(isinstance(cuts, (list, tuple)), "expected an ordered cut list")
    require(all(type(k) is int and 0 < k < size for k in cuts), "invalid internal cut")
    require(list(cuts) == sorted(set(cuts)), "cuts must be distinct and increasing")
    return set(cuts)


def splits(word):
    for j in range(len(word) + 1):
        for i in range(j + 1):
            yield word[:i], word[i:j], word[j:]


def min_occurrences(counts, charges, deficit):
    """Exact bounded knapsack; costs are occurrences, credit is removed word charge."""
    if deficit <= 0:
        return 0
    items = Counter((counts[w], q) for w, q in charges.items() if q)
    # attainable[k] is the maximum possible lost charge for at most k occurrences.
    upper_cost = sum(cost*n for (cost, _), n in items.items())
    attainable = [0] * (upper_cost + 1)
    for (cost, q), remaining in items.items():
        size = 1
        while remaining:
            take = min(size, remaining)
            width = cost * take
            for k in range(upper_cost, width - 1, -1):
                attainable[k] = max(attainable[k], attainable[k-width] + take*q)
            remaining -= take
            size *= 2
    return next(k for k in range(upper_cost+1) if attainable[k] >= deficit)


def proof(rows, counts, intervals, lengths):
    prices = {}
    budgets = [Counter(), Counter(), Counter()]
    seen = set()
    for word, role, piece, price in rows:
        require(isinstance(word, str) and word and type(role) is int and role in (0, 1, 2)
                and isinstance(piece, str) and type(price) is int and price >= 0,
                "invalid typed charge")
        address = word, role, piece
        require(address not in seen, "duplicate charge")
        seen.add(address)
        if word in counts:
            prices[address] = price
            budgets[role][piece] += price
    cap = sum(sum(v for _,v in account.most_common(44)) for account in budgets)
    charges = {
        w: min(sum(prices.get((w,r,p),0) for r,p in enumerate(parts)) for parts in splits(w))
        for w in counts
    }
    total = sum(charges.values())
    needed = total - cap
    cost = min_occurrences(counts, charges, needed)
    credits = defaultdict(Fraction)
    if needed > 0:
        shares = {w:Fraction(q,counts[w]) for w,q in charges.items() if q}
        for name, left, right, w in intervals:
            if w in shares:
                # Ends of the physical writing line cannot be flipped. A shared internal
                # endpoint contributes a share from each adjacent invariant token.
                for offset in range(max(1,left), min(right+1,lengths[name])):
                    credits[name,offset] += shares[w]
    adjacent = 0
    balance = Fraction(needed)
    for available in sorted(credits.values(),reverse=True):
        adjacent += 1
        balance -= available
        if balance <= 0:
            break
    require(balance <= 0, "constructive witness conflicts with charge that no edit can remove")
    return dict(budget=cap,total=total,occurrences=cost,adjacency=adjacent)


def compare_tree(given, wanted):
    if isinstance(wanted, dict):
        require(isinstance(given,dict) and set(given)==set(wanted), "proof keys mismatch")
        for k,v in wanted.items():
            compare_tree(given[k], v)
    else:
        require(type(given) is int and given == wanted, "integer certificate differs")


def audit(lines, prices, output, mode):
    """Reject a bad witness or proof. Return recomputed integer endpoints and schedule checks."""
    require(mode in {"witness", "lattice"}, "unrecognized reporting mode")
    stocks = output["stocks"]
    require(isinstance(stocks,(list,tuple)) and len(stocks)==3, "three role stocks required")
    for role in stocks:
        require(isinstance(role,(list,tuple)) and all(isinstance(s,str) for s in role)
                and len(role)==len(set(role)) and len(role)<=44, "invalid constructive stock")
    stocks = list(map(set,stocks))
    require(isinstance(output["cuts"],dict), "missing line segmentation witness")
    covered = set()
    lengths = {}
    counts = Counter()
    intervals = []
    upper = 0
    for name, text, it, zl in lines:
        require(name not in lengths and isinstance(text,str) and bool(text), "invalid source line")
        require(name in output["cuts"], "missing line cut witness")
        lengths[name] = n = len(text)
        cuts1, cuts2 = cutset(it,n), cutset(zl,n)
        either, both = cuts1 | cuts2, cuts1 & cuts2
        new = cutset(output["cuts"][name],n)
        if mode=="witness":
            upper += min(len(new ^ cuts1), len(new ^ cuts2))
        else:
            upper += len(new - either) + len(both - new)
        for a,b in pairwise([0,*sorted(new),n]):
            covered.add(text[a:b])
        endpoints = both | {0,n}
        for a,b in pairwise([0,*sorted(either),n]):
            if a in endpoints and b in endpoints:
                word = text[a:b]
                counts[word] += 1
                intervals.append((name,a,b,word))
    require(set(output["cuts"]) == lengths.keys(), "extraneous line cut witness")
    for word in covered:
        require(any(all(p in role for p,role in zip(parts,stocks,strict=True)) for parts in splits(word)),
                "constructive stocks cannot spell a proposed token")
    certificates = {name:proof(rows,counts,intervals,lengths) for name,rows in prices.items()}
    lower = max([0] + [max((p["occurrences"]+1)//2, p["adjacency"]) for p in certificates.values()])
    require(lower <= upper, "recomputed bounds contradict")
    answers = dict(upper=upper,lower=lower,proofs=certificates)
    for key,value in answers.items():
        compare_tree(output[key], value)
    return answers
