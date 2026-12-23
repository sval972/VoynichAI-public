"""Exposed fold zero only. Prediction process has no grade decoder."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import mmap
from pathlib import Path
import sys
import time

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
if sha256((TOOLS / "h003_fit_frames.py").read_bytes()).hexdigest() != (
        "aea34ab5c1f508a443371e134aa2098665ce87192beb2fdf868f7e95a7c29932"):
    sys.exit("Hold: fitting projection module changed")
from h003_fit_frames import EXPECTED, check, metadata, relations, selected_side

PRIVATE = ROOT / "tmp/h003_frame_practice_v1"
OUT = ROOT / "results/preparation/phase1/anonymous_retrieval"
METHODS = ("frames", "sole", "frequency", "copy")
CODE = ("tools/h003_retrieve.py", "tools/h003_retrieve_grade.py", "tools/h003_retrieve_checks.py",
        "tools/h003_fit_frames.py", "experiments/H003_ANONYMOUS_RETRIEVAL.md")


def pack(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(data):
    return sha256(data).hexdigest()


def pins():
    return {path: digest((ROOT / path).read_bytes()) for path in CODE}


def save(path, value, cap):
    data = pack(value)
    check(len(data) <= cap and time.process_time() < 60)
    with path.open("xb") as f:
        f.write(data)
    check(path.read_bytes() == data)
    return digest(data)


def slice_side(buf, ident, allow, side):
    head = b'{"id":"' + ident.encode("ascii") + b'","sides":[{"runs":['
    sep = b']},{"runs":['
    check(buf[:len(head)] == head and buf[-5:] == b"]}]}\n")
    pivot = buf.find(sep, len(head))
    check(pivot > 0 and buf.find(sep, pivot+1) == -1 and side in (0, 1))
    lo, hi = ((len(head), pivot), (pivot+len(sep), len(buf)-5))[side]
    return selected_side(buf, lo, hi, allow)


def project(meta, side):
    name, ident, entry, allow, freq = meta
    p = ROOT / "tmp/abbr_direction_blind" / (ident + ".json")
    check(p.resolve(strict=True) == p and p.stat().st_size <= 16*1024**2)
    with p.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
        check(digest(data) == entry["sha256"])
        runs = slice_side(data, ident, allow, side)
        check(digest(data) == entry["sha256"])
    sizes = Counter(g for g, words in runs for _ in words)
    check(sizes == dict(enumerate(freq)))
    check((len(sizes), len(runs), sum(sizes.values())) == EXPECTED[name])
    return runs


def describe(runs):
    return dict(run_order_sizes=digest(pack([(g, len(ws)) for g, ws in runs])),
                written=digest(pack(runs)), runs=len(runs), words=sum(len(ws) for _, ws in runs))


def unique(values):
    return next(iter(values)) if len(values) == 1 else None


def solve(train, queries):
    """All counts on other groups only. A query contributes no supporting relation."""
    freq = Counter(train)
    evidence, options = defaultdict(set), defaultdict(dict)
    for _, _, paths in relations(freq):
        if len(paths) == 1:
            _, rule, frame = paths[0]
            evidence[rule].add(frame)
    # Build a projection from longer words by deleting their possible spans.
    # Only this lookup uses query frames. Counts above are already fixed.
    frames = defaultdict(list)
    for x in set(queries):
        if len(x) >= 2:
            for i in range(len(x)):
                frames[x[:i], x[i+1:]].append((x, x[i]))
    for y in freq:
        for n in (2, 3, 4):
            for i in range(len(y)-n+1):
                frame = y[:i], y[i+n:]
                for x, a in frames.get(frame, ()):
                    # A second valid site makes this pair permanently ineligible.
                    if y in options[x]:
                        options[x][y] = None
                    else:
                        options[x][y] = len(evidence[a, y[i:i+n]] - {frame})
    answers = {}
    for x in set(queries):
        pool = {y: k for y,k in options[x].items() if k is not None}
        supported = {y for y,k in pool.items() if k >= 2}
        top = max((freq[y] for y in pool), default=0)
        answers[x] = (x not in freq, len(pool), len(supported),
                      unique(supported), unique(pool), unique({y for y in pool if freq[y] == top}), None)
    return [answers[x] for x in queries]


def predict(runs):
    groups = defaultdict(list)
    for g, words in runs:
        groups[g].extend(words)
    outputs = {}
    for g in sorted(groups):
        check(time.process_time() < 60)
        train = [x for h, ws in groups.items() if h != g for x in ws]
        outputs[g] = iter(solve(train, groups[g]))
    return [next(outputs[g]) for g, words in runs for _ in words]


def bind(runs, rows):
    result = describe(runs)
    check(len(rows) == result["words"] and all(len(r) == 7 for r in rows))
    result["method_sha256"] = {m:digest(pack([r[i] for r in rows]))
                               for i,m in enumerate(METHODS, 3)}
    result["records"] = digest(pack(rows))
    return result


def main():
    check(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize)
    check(sys.argv[1:] == ["predict"] and not OUT.exists() and not PRIVATE.exists())
    check(PRIVATE.resolve() == PRIVATE and OUT.resolve() == OUT)
    PRIVATE.mkdir(exist_ok=False)
    OUT.mkdir(parents=True, exist_ok=False)
    seal = dict(program=pins(), collections={})
    metas = list(metadata())
    check(len(metas) == 2)
    for meta in metas:
        name = meta[0]
        runs = project(meta, 1-meta[2]["expanded_side"])
        rows = predict(runs)
        receipt = bind(runs, rows)
        check(save(PRIVATE/(name+".json"), rows, 8*1024**2) == receipt["records"])
        seal["collections"][name] = receipt
    check(set(seal["collections"]) == set(EXPECTED) and pins() == seal["program"])
    print("two collections sealed", save(OUT/"seal.json", seal, 16384),
          round(time.process_time(), 3), "CPU seconds")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.exit("Hold prediction. No retry.")
