"""Fitting-only capacity. No model, estimates of accuracy, source XML or held-word decode."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import mmap
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "results/preparation/phase1/written_frames/counts.json"
PINS = {
    "results/feasibility/abbr_direction/custody_commitment.json":
        "69a16533877d7b078caeb418631d57b9ba44f1a7d2538d29a8a9b40439c2058a",
    "results/feasibility/abbr_direction/opened_custody_key.json":
        "c39c2a73920e8842d67d41bed91ea6fdb88bd1e2c84173b1b3961eccb8a1f187",
    "results/preparation/phase1/expansion_admission/counts.json":
        "5aaa311420e0b9c018d25966836237bc23336546bfca6b560390fe5671066d95",
    "results/preparation/phase1/mark_identity_practice/fit_custody.json":
        "a6d16c1b3853f7a2104ce2d12ce2cdf48636e91843ca35f13ed20d2d67188510",
}
START = time.process_time()
EXPECTED = {"Fontenay": (20, 1954, 9420), "BnF24432": (6, 2722, 10103)}


def check(ok):
    if not ok:
        raise ValueError("scope or consistency")


def bounds():
    check(time.process_time() - START < 60)


def metadata():
    def read(path, pin):
        data = (ROOT / path).read_bytes()
        check(sha256(data).hexdigest() == pin)
        return json.loads(data)

    commit, key, prior, receipt = [read(k, v) for k, v in PINS.items()]
    check(commit["key_sha256"] == list(PINS.values())[1] == prior["source_commitment"])
    check(commit["preparer_sha256"] == "b314800df151dc139af1f797df394a75f07b12d876108256d2878e077e864675")
    check(set(key["offers"]) == set(commit["offers"]) and len(key["offers"]) == 6)
    check({(e["collection"], e["kind"]) for e in key["offers"].values()} ==
          {(n, kind) for n in EXPECTED for kind in ("true", "sham", "unchanged")})
    for ident, e in key["offers"].items():
        check(re.fullmatch("[0-9a-f]{24}", ident) and e["sha256"] == commit["offers"][ident])
        if e["kind"] != "true":
            continue
        name = e["collection"]
        freq = key["support"][name]["family_tokens"]
        a, b = [0, 0], []
        for g, n in sorted(freq.items(), key=lambda pair: (-pair[1], pair[0])):
            k = int(a[0] > a[1])
            a[k] += n
            if k == 0:
                b.append(g)
        fit = sorted(b)
        previous = prior["collections"][name]
        check(set(freq) - set(fit) == set(previous["groups"]) and a == previous["tokens_by_fold"])
        ng, nr, nw = EXPECTED[name]
        check((len(fit), a[0]) == (ng, nw))
        check(receipt[name] == dict(offer_hash=e["sha256"], key_hash=commit["key_sha256"],
              fit_groups=fit, both_sides_aligned_runs=nr, fit_words=nw))
        check(set(e["groups"]) == set(freq) and len(set(e["groups"].values())) == len(freq))
        allow = {e["groups"][g].encode("ascii"): i for i, g in enumerate(fit)}
        check(e["expanded_side"] in (0, 1))
        yield name, ident, e, allow, [freq[g] for g in fit]


def selected_side(buf, lo, hi, allow):
    # The pinned writer emits fixed run headers. Seek the next header without
    # parsing or returning any unselected word list, run length or row.
    marker = b'{"group":"'
    tag = b'","words":'
    pos = lo
    kept = []
    while True:
        pos = buf.find(marker, pos, hi)
        if pos < 0:
            break
        pos += len(marker)
        group = buf[pos:pos+20]
        pos += 20
        if group not in allow:
            continue
        check(buf[pos:pos+len(tag)] == tag)
        start = pos + len(tag)
        stop = buf.find(b"}", start, hi)
        check(stop > start and group in allow)
        check(buf[start-len(tag)-20:start] == group + tag)
        words = json.loads(buf[start:stop])
        check(type(words) is list and words)
        check(all(type(w) is list and w and all(type(c) is int and 1 <= c <= 65535
                                                 for c in w) for w in words))
        kept.append((allow[group], tuple(map(tuple, words))))
        pos = stop+1
    return kept


def project(buf, ident, allow, expanded):
    head = b'{"id":"' + ident.encode("ascii") + b'","sides":[{"runs":['
    middle = b']},{"runs":['
    check(buf[:len(head)] == head)
    check(buf[-5:] == b"]}]}\n")
    pivot = buf.find(middle, len(head))
    check(pivot > 0 and buf.find(middle, pivot+1) == -1)
    sides = [selected_side(buf, len(head), pivot, allow),
             selected_side(buf, pivot+len(middle), len(buf)-5, allow)]
    x, y = sides[1-expanded], sides[expanded]
    kept = []
    for (g, xs), (h, ys) in zip(x, y, strict=True):
        check(g == h)
        kept.extend((g, a, b) for a, b in zip(xs, ys, strict=True))
    return len(x), kept


def fit_only():
    for name, ident, e, allow, freq in metadata():
        p = ROOT / "tmp/abbr_direction_blind" / (ident + ".json")
        check(p.resolve(strict=True) == p and p.stat().st_size <= 16*1024**2)
        with p.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as buf:
            check(sha256(buf).hexdigest() == e["sha256"])
            nr, rows = project(buf, ident, allow, e["expanded_side"])
            check(sha256(buf).hexdigest() == e["sha256"])
        check((len(allow), nr, len(rows)) == EXPECTED[name])
        check(Counter(g for g, x, y in rows) == dict(enumerate(freq)))
        yield name, rows


def routes(x, y):
    """Site, local rule, literal frame. Each token is a tuple of opaque units."""
    width = len(y) - len(x) + 1
    if len(x) >= 2 and 2 <= width <= 4:
        for i, a in enumerate(x):
            if x[:i] == y[:i] and x[i+1:] == y[i+width:]:
                yield i, (a, y[i:i+width]), (x[:i], x[i+1:])


def relations(forms):
    """All within-word edges on written types, without labels, known marks or answer menus."""
    frames = defaultdict(list)
    for x in set(forms):
        if len(x) >= 2:
            for i in range(len(x)):
                frames[x[:i], x[i+1:]].append(x)
    for y in set(forms):
        for width in (2, 3, 4):
            if len(y) <= width:
                continue
            for i in range(len(y)-width+1):
                for x in frames.get((y[:i], y[i+width:]), ()):
                    # Emit once per pair but retain every site.
                    paths = tuple(routes(x, y))
                    if i == paths[0][0]:
                        yield x, y, paths


def written_index(written):
    # No editor field enters this function. A pair is attested outside an
    # exclusion iff BOTH endpoint group sets have a surviving member.
    index = defaultdict(list)
    for x, y, paths in relations(written):
        for _, rule, frame in paths:
            index[rule].append((frame, written[x], written[y], len(paths) == 1))
    return index


def eligibility(rows):
    owners, unchanged = defaultdict(set), defaultdict(set)
    for group, x, y in rows:
        owners[x].add(group)
        if x == y:
            unchanged[x].add(group)
    return written_index(owners), unchanged


def supported(rule, frame, index, excluded, unique):
    # Given a rule, the frame identifies both endpoint types exactly.
    seen = set()
    for other, shorts, longs, single in index.get(rule, ()):
        if other == frame or (unique and not single):
            continue
        if shorts - excluded and longs - excluded:
            seen.add(other)
            if len(seen) == 2:
                return True
    return False


def capacity(rows, index, unchanged, omit=None):
    counts = Counter({k: 0 for k in (
        "words", "changed", "eligible", "explanations", "unique", "ambiguous",
        "attested", "attested_unique", "attested_ambiguous",
        "any_route_support", "unique_query_any_donors", "supported")})
    joint = Counter()
    for g, x, y in rows:
        if g == omit:
            continue
        counts["words"] += 1
        if x == y:
            continue
        counts["changed"] += 1
        paths = list(routes(x, y))
        if not paths:
            continue
        unique = len(paths) == 1
        counts["eligible"] += 1
        counts["explanations"] += len(paths)
        counts["unique" if unique else "ambiguous"] += 1
        excluded = {g, omit}
        if not unchanged.get(y, set()) - excluded:
            continue
        counts["attested"] += 1
        counts["attested_unique" if unique else "attested_ambiguous"] += 1
        if any(supported(rule, frame, index, excluded, False) for _, rule, frame in paths):
            counts["any_route_support"] += 1
            counts["unique_query_any_donors"] += unique
        if not unique:
            continue
        _, rule, frame = paths[0]
        if supported(rule, frame, index, excluded, True):
            counts["supported"] += 1
            joint[g, x, y, rule, frame] += 1
    check(counts["supported"] == sum(joint.values()) <= counts["unique_query_any_donors"]
          <= counts["any_route_support"] <= counts["attested"] <= counts["eligible"])
    for i, label in enumerate(("groups", "inputs", "full_forms", "rules", "frames")):
        marginal = Counter()
        for item, n in joint.items():
            marginal[item[i]] += n
        counts[label] = len(marginal)
        counts["max_"+label] = max(marginal.values(), default=0)
    counts["input_answer_pairs"] = len({(x, y) for _, x, y, _, _ in joint})
    counts["group_input_pairs"] = len({(g, x) for g, x, _, _, _ in joint})
    return dict(counts), Counter({g: sum(n for key, n in joint.items() if key[0] == g)
                                  for g in {r[0] for r in rows}})


def measure(name, rows):
    index, unchanged = eligibility(rows)
    base, group = capacity(rows, index, unchanged)
    deletion = []
    for g in range(EXPECTED[name][0]):
        bounds()
        reduced, per_group = capacity(rows, index, unchanged, omit=g)
        check(all(n <= group[h] for h, n in per_group.items()))
        deletion.append(dict(own_supported=group[g], own_words=base["words"]-reduced["words"],
                             own_changed=base["changed"]-reduced["changed"], remaining=reduced))
    check(sum(r["own_supported"] for r in deletion) == base["supported"])
    check(sum(r["own_changed"] for r in deletion) == base["changed"])
    return dict(all_fit=base, leave_one_group_out=deletion)


def main():
    check(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize)
    check(sys.argv[1:] == ["counts"] and not OUTPUT.exists())
    results = {name: measure(name, rows) for name, rows in fit_only()}
    check(set(results) == set(EXPECTED))
    data = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("ascii")
    check(len(data) <= 131072)
    bounds()
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    with OUTPUT.open("xb") as f:
        f.write(data)
    print("counts only", len(data), "bytes", round(time.process_time()-START, 3), "CPU seconds")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.exit("Hold for supervision. No wider read or replacement.")
