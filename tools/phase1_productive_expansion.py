"""Historical preparation. The only held target operations count changes and novelty."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys

from tools.phase1_expansion_admission import load

KEY = "H003-skeleton-control-2026-12-06-v1"
OUT = Path("results/preparation/phase1/productive_expansion")
SEAL = Path("tmp/phase1_productive_expansion_sealed")
MODES = ("genuine", "skeleton", "global")


def encode(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode()


def store(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    if path.exists():
        assert path.read_bytes() == data
    else:
        with path.open("xb") as stream:
            stream.write(data)
    return sha256(data).hexdigest()


def frame(word, marks):
    return tuple(None if sign in marks else sign for sign in word)


class Convention:
    def __init__(self, mode, marks):
        self.mode, self.marks = mode, tuple(sorted(marks))

    @lru_cache(maxsize=None)
    def permutation(self, skeleton):
        order = sorted(self.marks, key=lambda c: (sha256(encode([KEY, skeleton, c])).digest(), c))
        return dict(zip(self.marks, order, strict=True))

    def apply(self, word):
        skeleton = frame(word, self.marks)
        if self.mode == "genuine" or None not in skeleton:
            return word
        perm = self.permutation("global" if self.mode == "global" else skeleton)
        out = tuple(perm.get(sign, sign) for sign in word)
        assert frame(out, self.marks) == skeleton
        inverse = {y: x for x, y in perm.items()}
        assert tuple(inverse.get(c, c) for c in out) == word
        return out


def location(word, marks):
    return [j for j, c in enumerate(word) if c in marks]


def substitution(x, y, j):
    end = len(y) - (len(x)-j-1)
    if end <= j or x[:j] != y[:j] or x[j+1:] != y[end:]:
        return None
    return y[j:end]


class Reader:
    def __init__(self, rows):
        self.marks = {c for _, x, _ in rows for c in x} - {c for _, _, y in rows for c in y}
        self.words = defaultdict(set)
        examples, groups, stems = defaultdict(set), defaultdict(set), defaultdict(set)
        positions = defaultdict(Counter)
        for group, x, y in rows:
            self.words[x].add(y)
            loc = location(x, self.marks)
            if len(loc) != 1:
                continue
            j = loc[0]
            mark = x[j]
            repl = substitution(x, y, j)
            examples[mark].add(repl)
            groups[mark].add(group)
            stems[mark].add((x[:j], x[j+1:]))
            positions[len(x), j][repl] += 1
        self.rules = {m: next(iter(v)) for m, v in examples.items()
                      if len(v) == 1 and None not in v and len(groups[m]) >= 2 and len(stems[m]) >= 2}
        self.positions = {}
        for k, tab in positions.items():
            best = [r for r, n in tab.items() if n == max(tab.values())]
            if len(best) == 1 and best[0] is not None:
                self.positions[k] = best[0]

    def call(self, x):
        loc = location(x, self.marks)
        table = self.words.get(x, ())
        lookup = next(iter(table)) if len(table) == 1 else None
        calls = dict(productive=None, position=None, lookup=lookup, copy=x)
        if not loc:
            calls.update(productive=x, position=x)
        elif len(loc) == 1:
            j = loc[0]
            for method, replacement in (("productive", self.rules.get(x[j])),
                                        ("position", self.positions.get((len(x), j)))):
                if replacement:
                    calls[method] = x[:j] + replacement + x[j+1:]
        return calls


def imbalance(original, recoded, marks):
    a, b = [Counter(c for x in seq for c in x if c in marks) for seq in (original, recoded)]
    assert a.total() == b.total()
    return dict(mark_occurrences=a.total(), represented_before=len(a), represented_after=len(b),
                largest_absolute_count_difference=max((abs(a[c]-b[c]) for c in marks), default=0),
                total_variation=sum(abs(a[c]-b[c]) for c in marks)/(2*a.total()) if a else 0)


def run_arms(training, queries):
    # There are no held target/scope flags, widths or candidate answers in this interface.
    marks = Reader(training).marks
    results, fits = {}, {}
    for mode in MODES:
        convention = Convention(mode, marks)
        fit = [(g, convention.apply(x), y) for g, x, y in training]
        inputs = [convention.apply(x) for x in queries]
        reader = Reader(fit)
        all_x = [x for _,x,_ in training] + queries
        forward = dict(zip(all_x, [x for _,x,_ in fit] + inputs, strict=True))
        assert len(set(forward.values())) == len(forward)
        rows = [(x, reader.call(x)) for x in inputs]
        fits[mode] = dict(known_marks=len(reader.marks), productive_rules=len(reader.rules),
                          fit_frequency=imbalance([x for _,x,_ in training],[x for _,x,_ in fit],marks),
                          query_frequency=imbalance(queries, inputs, marks))
        results[mode] = rows
    for j, x in enumerate(queries):
        base = results["genuine"][j][1]
        assert all(results[m][j][1]["lookup"] == base["lookup"] for m in MODES)
        for method in ("productive", "position"):
            assert results["global"][j][1][method] == base[method]
    return marks, results, fits


def fixtures():
    def w(s): return tuple(s)
    train = [(g,w(x),w(y)) for g,x,y in (("a","a#","aer"),("b","b#","ber"),("a","a!","aas"),
             ("b","b!","bus"),("a","no","no"),("a","a#z","aerz"),("b","z","z"))]
    query = list(map(w, ("c#","c!","no","c#!","c#","zzz")))
    marks, rows, _ = run_arms(train, query)
    assert marks==set("#!")
    assert [r["productive"] for _,r in rows["genuine"]] == [w("cer"),None,w("no"),None,w("cer"),w("zzz")]
    for extra in (("a","a#","raer"),("a","a#","a"),("a","a#","air")):
        r=Reader(train+[(extra[0],w(extra[1]),w(extra[2]))])
        assert r.call(w("c#"))["productive"] is None
    assert not Reader(train[:1]).rules
    print("Planted transfer, inconsistent readings, missing support, decoys, recoding and lookup checks passed.")


def inputs(arms, support):
    source, expanded = arms["true"]
    groups = [set(),set()]
    sizes = [0,0]
    for g,n in sorted(support["family_tokens"].items(), key=lambda t:(-t[1],t[0])):
        i=int(sizes[0]>sizes[1])
        groups[i].add(g)
        sizes[i]+=n
    return source, expanded, groups


def records(src, exp, groups):
    return [(g, x, y) for (g,n),ws in sorted(src.items()) if g in groups
            for x,y in zip(ws,exp[g,n],strict=True)]


def evaluate(name, arms, support, practice):
    src, exp, (fit, held) = inputs(arms, support)
    if practice:
        held={min(fit)}
        fit=fit-held
    train=records(src,exp,fit)
    # Choose every held position by group and original run ordering, without its paired output.
    addresses=[(g,n,j) for (g,n),ws in sorted(src.items()) if g in held for j in range(len(ws))]
    words=[src[g,n][j] for g,n,j in addresses]
    marks, rows, fits = run_arms(train,words)
    path=SEAL/("practice" if practice else "held")/(name+".json")
    pin=store(path,encode(dict(addresses=addresses, calls=rows))+b"\n")
    seen_skeleton={frame(x,marks) for _,x,_ in train}
    seen_word={x for _,x,_ in train}
    seen_out={y for _,_,y in train}
    counts=defaultdict(Counter)
    output_types=defaultdict(set)
    for i,(g,n,j) in enumerate(addresses):
        x=words[i]
        # Custody counts change status and novelty only; it never compares a held prediction to y.
        y=exp[g,n][j]
        c=counts[g]
        c["all"]+=1
        c["all_changed"]+=int(x!=y)
        c["all_input_unseen"]+=int(x not in seen_word)
        c["all_expansion_unseen"]+=int(y not in seen_out)
        if frame(x,marks) in seen_skeleton:
            continue
        c["primary"]+=1
        c["changed" if x!=y else "unchanged"]+=1
        c["primary_expansion_unseen"]+=int(y not in seen_out)
        c["primary_single_mark"]+=int(len(location(x,marks))==1)
        c["unchanged_with_mark"]+=int(x==y and any(k in marks for k in x))
        noncopy={}
        for mode in MODES:
            w, calls=rows[mode][i]
            for method,p in calls.items():
                status="abstain" if p is None else ("copy" if p==w else "noncopy")
                c[f"{mode}/{method}/{status}"]+=1
                if p:
                    output_types[mode,method,"nonempty"].add(p)
                if status=="noncopy":
                    output_types[mode,method,"noncopy"].add(p)
                if method=="productive":
                    noncopy[mode]=p if status=="noncopy" else None
        c["informative_disagreement"]+=int(noncopy["genuine"]!=noncopy["skeleton"])
        c["distinct_noncopy_both"]+=int(all(noncopy[m] for m in ("skeleton","genuine")) and noncopy["genuine"]!=noncopy["skeleton"])
    totals=sum(counts.values(),Counter())
    return dict(fit_groups=len(fit), held_groups=len(held), training_slots=len(train), fit_support=fits, calls_sha256=pin,
                groups=counts, totals=totals, informative_groups=sum(c["informative_disagreement"]>0 for c in counts.values()),
                prediction_types={"/".join(k):len(v) for k,v in output_types.items()})


def main(action):
    fixtures()
    if action=="fixtures":
        return
    assert action in ("practice","held")
    arms,support,commit=load()
    if action=="held":
        receipt=json.loads((OUT/"practice.json").read_bytes())
        for name in arms:
            assert sha256((SEAL/"practice"/(name+".json")).read_bytes()).hexdigest()==receipt[name]["calls_sha256"]
    summaries={n:evaluate(n,a,support[n],action=="practice") for n,a in arms.items()}
    print(store(OUT/(action+".json"),encode(summaries)+b"\n"))
    for n,s in summaries.items():
        print(n,s["held_groups"],s["informative_groups"],{k:s["totals"].get(k,0) for k in
            ("primary","changed","unchanged","genuine/productive/noncopy","skeleton/productive/noncopy","informative_disagreement","distinct_noncopy_both")})


if __name__=="__main__":
    main(sys.argv[1])
