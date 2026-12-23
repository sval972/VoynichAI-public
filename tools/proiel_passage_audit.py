"""Independent E2397 exact replay. Direct execution runs invented examples only.

The importing, release-guarded driver owns file access. This module never opens a
source, response, truth or prediction file. Each reader call takes one packet.
"""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations


F = Fraction
METHODS = ("paired", "deranged", "length_frequency", "centrality")


def _word_signatures(training):
    signature = defaultdict(set)
    for row, bag in enumerate(training):
        for word in set(bag):
            signature[word].add(row)
    return {word: frozenset(rows) for word, rows in signature.items()}


def _votes(query, offers, greek, gothic):
    left = _word_signatures(greek)
    right = _word_signatures(gothic)
    populations = Counter(right.values())
    scale = len(set(query))
    amount = Counter()
    for word in set(query):
        sig = left.get(word)
        if sig and populations[sig]:
            amount[sig] += F(1, scale * len(sig) * populations[sig])
    return {
        candidate: sum((amount[right[w]] for w in set(bag) if w in right), F(0))
        for candidate, bag in offers.items()
    }


def _frequency(bag, counts, k):
    return F(sum(counts[word] for word in bag), len(bag) * k)


def audit_scores(packet):
    """Produce all four exact score vectors from a single stateless input."""
    pairs = packet["seeds"]
    greek, gothic = (list(col) for col in zip(*pairs))
    k = len(pairs)
    remap = packet["derangement"]
    if sorted(remap) != list(range(k)) or any(i == j for i, j in enumerate(remap)):
        raise ValueError("expected a derangement of the local seed rows")
    offers = packet["offers"]
    query = packet["query"]
    if len(offers) != 4 or not all([query, *offers.values(), *greek, *gothic]):
        raise ValueError("four nonempty offers and nonempty query and seed bags required")
    gf, tf = (Counter(w for row in col for w in row) for col in (greek, gothic))
    goal_length = F(len(query) * tf.total(), gf.total())
    mean_difference = (
        sum(_frequency(row, tf, k) for row in gothic)
        - sum(_frequency(row, gf, k) for row in greek)
    ) / k
    goal_freq = _frequency(query, gf, k) + mean_difference
    properties = {c: (len(bag), _frequency(bag, tf, k)) for c, bag in offers.items()}
    lf = {}
    centrality = {}
    for c, (length, freq) in properties.items():
        lf[c] = 1 / (1 + abs(length - goal_length) + abs(freq - goal_freq))
        distance = sum(
            abs(length - other_length) + abs(freq - other_freq)
            for d, (other_length, other_freq) in properties.items() if d != c
        )
        centrality[c] = 1 / (1 + distance / 3)
    return {
        "paired": _votes(query, offers, greek, gothic),
        "deranged": _votes(query, offers, greek, [gothic[i] for i in remap]),
        "length_frequency": lf,
        "centrality": centrality,
    }


def _rank(scores):
    ordered = sorted(scores.values(), reverse=True)
    winners = sorted(k for k, s in scores.items() if s == ordered[0])
    return ordered[0], ordered[0] - ordered[1], winners


def _data(inputs, truth):
    if set(inputs) != set(truth):
        raise ValueError("input calls and answer records differ")
    counts = Counter()
    records = {}
    for serial, packet in inputs.items():
        answer = truth[serial]
        k = answer["k"]
        if len(packet["seeds"]) != k or type(answer["present"]) is not bool:
            raise ValueError("invalid seed count or arm")
        present = answer["present"]
        if present != (answer["answer"] in packet["offers"]) or (
            not present and answer["answer"] is not None
        ):
            raise ValueError("invalid canonical answer in this call")
        counts[(k, answer["book"], answer["chapter"], present)] += 1
        offers = {c: Counter(bag) for c, bag in packet["offers"].items()}
        equal_pairs = [(a, b) for a, b in combinations(offers, 2) if offers[a] == offers[b]]
        records[serial] = {
            "truth": answer, "scores": audit_scores(packet), "equal_bags": equal_pairs,
        }
    for (k, book, chapter, present), count in counts.items():
        if count != 1 or counts[(k, book, chapter, not present)] != 1:
            raise ValueError("each query chapter must contribute one call of each arm")
    return records


def _call(top, gap, winners, threshold):
    if threshold is None or gap == 0 or top == 0 or gap < F(threshold):
        return None
    return winners[0]


def _arm_category(answer, call):
    if call is None:
        return "abstained_present" if answer["present"] else "refused_absent"
    if call == answer["answer"]:
        return "correct_present"
    return "wrong_present" if answer["present"] else "accepted_absent"


def calibrate(inputs, truth):
    """Frozen threshold for each budget/method. None is positive infinity."""
    records = _data(inputs, truth)
    result = {}
    for k in sorted({r["k"] for r in truth.values()}):
        group = [r for r in records.values() if r["truth"]["k"] == k]
        max_false = (len(group) // 2) // 15
        thresholds = {}
        for method in METHODS:
            rows = [(r["truth"], _rank(r["scores"][method])) for r in group]
            margins = {gap for _, (_, gap, _) in rows if gap > 0}
            best_correct = best_false = 0
            threshold = None
            # Descending traversal keeps the highest threshold on an exact tie.
            for candidate in sorted(margins, reverse=True):
                counts = Counter(
                    _arm_category(ans, _call(*rank, candidate)) for ans, rank in rows
                )
                wp, fa = counts["wrong_present"], counts["accepted_absent"]
                if max(wp, fa) > max_false:
                    continue
                cp = counts["correct_present"]
                if (cp, -(wp + fa)) > (best_correct, -best_false):
                    best_correct, best_false, threshold = cp, wp + fa, candidate
            thresholds[method] = None if threshold is None else str(threshold)
        result[str(k)] = thresholds
    return result


def audit(inputs, truth, thresholds):
    """Grade the immutable policy including every paired query and all comparators."""
    records = _data(inputs, truth)
    details = {}
    counts = defaultdict(Counter)
    by_book = defaultdict(Counter)
    for serial, rec in records.items():
        ans = rec["truth"]
        k, book = ans["k"], ans["book"]
        case = {}
        for method, scores in rec["scores"].items():
            top, gap, winners = _rank(scores)
            call = _call(top, gap, winners, thresholds[str(k)][method])
            outcome = _arm_category(ans, call)
            tally = counts[(k, method)]
            tally[outcome] += 1
            by_book[(k, method, book)][outcome] += 1
            arm = "present" if ans["present"] else "absent"
            if top == 0:
                top_rank = "zero"
            elif len(winners) == 1:
                top_rank = "unique"
            else:
                top_rank = "tie"
            tally[f"{arm}_raw_{top_rank}"] += 1
            if ans["present"]:
                true_rank = top_rank if ans["answer"] in winners else "miss"
                tally[f"present_truth_{true_rank}"] += 1
            tally[f"{arm}_literal_equal_pairs"] += len(rec["equal_bags"])
            tally[f"{arm}_with_literal_equal_pair"] += bool(rec["equal_bags"])
            true_bag_tied = any(ans["answer"] in pair for pair in rec["equal_bags"])
            if ans["present"]:
                tally["present_literal_answer_tied"] += true_bag_tied
            case[method] = {
                "scores": {c: str(v) for c, v in scores.items()},
                "gap": str(gap), "top": winners, "call": call, "outcome": outcome,
            }
        details[serial] = {"methods": case, "literal_equal_pairs": rec["equal_bags"]}
    summary = {}
    for k in sorted({row["k"] for row in truth.values()}):
        n = sum(row["k"] == k and row["present"] for row in truth.values())
        totals = {m: counts[k, m] for m in METHODS}
        primary = totals["paired"]

        def gain(exclude_book):
            adjusted = {}
            for method in METHODS:
                omitted = by_book[(k, method, exclude_book)]["correct_present"]
                adjusted[method] = totals[method]["correct_present"] - omitted
            return adjusted["paired"] - max(adjusted[m] for m in METHODS[1:])

        books = {row["book"] for row in truth.values() if row["k"] == k}
        omissions = {book: gain(book) for book in sorted(books)}
        tests = {
            "correct_present": primary["correct_present"] >= (n + 2) // 3,
            "wrong_present": primary["wrong_present"] <= n // 15,
            "accepted_absent": primary["accepted_absent"] <= n // 15,
            "gain": gain(None) >= (n + 9) // 10,
            "book_omissions": all(value > 0 for value in omissions.values()),
        }
        for method in METHODS:
            for label in ("correct_present", "wrong_present", "abstained_present",
                          "accepted_absent", "refused_absent"):
                totals[method].setdefault(label, 0)
        summary[str(k)] = {
            "n": n, "methods": totals, "gain": gain(None), "omit_book_gain": omissions,
            "checks": tests, "all_met": all(tests.values()),
        }
    return {"summary": summary, "calls": details}


def synthetic():
    packet = {
        "seeds": [[["A", "C"], ["I", "K"]], [["B", "C"], ["J", "K"]]],
        "query": ["A", "C"],
        "offers": {"s1": ["I", "K"], "s2": ["J", "K"], "s3": ["Z"], "s4": ["Q"]},
        "derangement": [1, 0],
    }
    scores = audit_scores(packet)
    assert scores["paired"] == dict(s1=F(3, 4), s2=F(1, 4), s3=0, s4=0)
    assert scores["deranged"] == dict(s1=F(1, 4), s2=F(3, 4), s3=0, s4=0)
    assert scores["length_frequency"] == dict(s1=1, s2=1, s3=F(4, 11), s4=F(4, 11))
    assert all(x == F(6, 13) for x in scores["centrality"].values())
    # Duplicate forms in a seed do not change their signature, but repeated
    # tokens in a bag do contribute to its average frequency for the baseline.
    repeated = {**packet, "query": ["A", "A", "C", "Z"]}
    assert audit_scores(repeated)["paired"]["s1"] == F(1, 2)
    absent_packet = {**packet, "query": ["UNSEEN"]}
    inputs = {"case1": packet, "case2": absent_packet}
    row = dict(book="invented", chapter=7, query_id="toy", k=2)
    truth = {
        "case1": {**row, "present": True, "answer": "s1"},
        "case2": {**row, "present": False, "answer": None},
    }
    thresholds = calibrate(inputs, truth)
    assert thresholds["2"] == dict(paired="1/2", deranged=None,
                                    length_frequency=None, centrality=None)
    result = audit(inputs, truth, thresholds)["summary"]["2"]
    assert result["methods"]["paired"]["correct_present"] == 1
    assert result["methods"]["paired"]["absent_raw_zero"] == 1
    assert not result["all_met"] and result["omit_book_gain"] == {"invented": 0}
    equal = {**packet, "offers": {**packet["offers"], "s2": ["K", "I"]}}
    tie = audit({**inputs, "case1": equal}, truth, thresholds)["summary"]["2"]
    assert tie["methods"]["paired"]["present_truth_tie"] == 1
    assert tie["methods"]["paired"]["present_literal_answer_tied"] == 1
    assert tie["methods"]["paired"]["abstained_present"] == 1
    assert _call(F(1), F(1, 10), ["win"], "1/10") == "win"
    assert _call(F(1), F(1, 10), ["win"], "1/9") is None
    print("Independent replay synthetic checks passed.")


if __name__ == "__main__":
    synthetic()
