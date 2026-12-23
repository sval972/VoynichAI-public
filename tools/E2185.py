"""Interruptions in complete word order at exact directed word-pair counts."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2184 as passage

floor = passage.floor
base, page, encode, markers = passage.base, passage.page, passage.encode, passage.markers
SOURCE, VIEWS, HARD_SECONDS = passage.SOURCE, passage.VIEWS, passage.HARD_SECONDS
REG = "data/metadata/E2185_registration.json"
PROTOCOL = "experiments/E2185_FIXED_DIRECTED_WORD_PAIRS_PROTOCOL.md"
CODE = "tools/E2185.py"
OUT = "results/E2185"
PANELS = ("UNION", "EXACT", "DISTINCT_ONE", "SHAPE")
LIMITS = {"UNION": (1000, 65, 15), "EXACT": (1000, 40, 12),
          "DISTINCT_ONE": (1000, 40, 12), "SHAPE": (1000, 65, 15)}
MARGIN = passage.MARGIN
NONE, SHAPE, DISTINCT, EXACT = range(4)


@lru_cache(maxsize=16384)
def shape(w):
    return floor.joint.shape(w)


def category(a, b, c):
    marks = shape(a)
    if marks == shape(b) or marks != shape(c):
        return NONE
    if a == c:
        return EXACT
    if sum(x != y for x, y in zip(a, c, strict=True)) == 1:
        return DISTINCT
    return SHAPE


def select(k, panel):
    return (k >= DISTINCT, k == EXACT, k == DISTINCT, k != NONE)[panel]


def compressed(left, right, b):
    lc = Counter(v[1] for v in left)
    rc = Counter(v[2] for v in right)
    amounts = Counter()
    for a, c in product(lc, rc):
        amounts[category(a, b, c)] += lc[a] * rc[c]
    right_labels = {v[0] for v in right}
    for index, a, c in left:
        if index in right_labels:
            amounts[category(a, b, c)] -= 1
    assert all(n >= 0 for n in amounts.values())
    return tuple(amounts[j] for j in range(4))


@lru_cache(maxsize=32768)
def audit_label(a, b, c):
    ga, gb, gc = (floor.joint.shape(w) for w in (a,b,c))
    if ga == gc and ga != gb:
        distance = sum(x != y for x,y in zip(a,c,strict=True))
        return 3 if distance == 0 else 2 if distance == 1 else 1
    return 0


def independent(left, right, b):
    counts = [0]*4
    for (i, a, _), (j, _, c) in product(left, right):
        if i != j:
            counts[audit_label(a, b, c)] += 1
    return tuple(counts)


def tape(rows, audit):
    nodes = [r["word"] for r in rows]
    locations = defaultdict(list)
    if audit:
        for b in sorted(set(nodes)):
            locations[b] = [i for i, a in enumerate(nodes) if b == a]
    else:
        for i, b in enumerate(nodes):
            locations[b].append(i)
    evaluate = independent if audit else compressed
    values = {}
    for b, indices in locations.items():
        blocks = [(j, nodes[hi-1], nodes[lo+1])
                  for j, (lo, hi) in enumerate(zip(indices, indices[1:]))]
        for j, pos in enumerate(indices):
            if pos==0 or pos==len(nodes)-1:
                continue
            a, c = nodes[pos-1], nodes[pos+1]
            left = blocks if j else [(-1, a, b)]
            right = blocks if j < len(blocks) else [(-2, b, c)]
            counts = evaluate(left, right, b)
            k = category(a, b, c)
            assert counts[k] > 0
            values[pos] = (k, *counts)
    assert sorted(values) == list(range(1, len(nodes)-1))
    edges = Counter(zip(nodes,nodes[1:]))
    return dict(words=len(rows), observations=[values[j] for j in sorted(values)],
                edges_sha256=sha256(encode(sorted(edges.items()))).hexdigest(),
                slots_sha256=sha256(encode([(r["locus"],r["i"]) for r in rows])).hexdigest())


def summarize(book, panel, n, seed, audit):
    counts = Counter()
    effects = {}
    expected = Fraction()
    for g, pages in book.items():
        values = [row for roles in pages.values() for info in roles.values() for row in info["observations"]]
        if not values:
            continue
        hits = sum(select(row[0],n) for row in values)
        p = [Fraction(sum(x for k,x in enumerate(row[1:]) if select(k,n)),sum(row[1:]))
             for row in values]
        exp = sum(p)
        informative = sum(0 < prob < 1 for prob in p)
        counts.update(dict(windows=len(values), observed=hits, informative=informative,
                           groups=1, informative_groups=int(informative > 0)))
        effects[g] = (hits-exp)/len(values)
        expected += exp
    qualifies = all(counts[k] >= minimum for k,minimum in
                   zip(("windows","informative","informative_groups"),LIMITS[panel],strict=True))
    test = (floor.memory.infer(effects, seed, audit,MARGIN)
            if qualifies else dict(status="UNASSESSABLE"))
    return dict(**counts, expected=float(expected), test=test)


def verdict(views):
    appearances = [v["panels"]["UNION"]["test"]["status"] for v in views.values()]
    if "UNASSESSABLE" in appearances:
        return "UNASSESSABLE_LEXICAL_PRIMARY"
    if appearances == ["POSITIVE","POSITIVE"]:
        return "BOTH_LEXICAL_EXCESS_AT_EXACT_WORD_PAIRS"
    if appearances == ["NEGATIVE","NEGATIVE"]:
        return "BOTH_LEXICAL_DEPLETION_AT_EXACT_WORD_PAIRS"
    if appearances == ["EQUIVALENT","EQUIVALENT"]:
        return "BOTH_LEXICAL_EQUIVALENT"
    return "OPEN_OR_MIXED"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    assert floor.grouped.prior.whole.prior.prefix.role.__module__=="tools.E1711"
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    original = floor.grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for i, v in enumerate(VIEWS):
        groups = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
        for r in original[v]:
            groups[r["group"]][r["page"]][r["role"]].append(r)
        book = {}
        for g, pages in sorted(groups.items()):
            book[g] = {p:{k:tape(rs,audit) for k,rs in sorted(roles.items())}
                       for p,roles in sorted(pages.items())}
            checkpoint(dict(view=v, group=g, pages=len(pages)))
        result = {p:summarize(book,p,j,2185000+1000*i+100*j,audit) for j,p in enumerate(PANELS)}
        assert result["UNION"]["observed"] == result["EXACT"]["observed"] + result["DISTINCT_ONE"]["observed"]
        if not owned:
            assert result["UNION"]["windows"] == (4514,12121)[i]
            assert tuple(result[p]["observed"] for p in PANELS[1:]) == ((44,64,315),(129,170,936))[i]
        views[v] = dict(words=len(original[v]),panels=result,ledger=book)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)

def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        if peak >= 768*1024**2 or time.monotonic()-start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row))
                stream.flush()
                assert stream.tell()<1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path,digest,True)
            result = evaluate(raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise

def brute(nodes, b, positions):
    breaks = tuple(zip(positions,positions[1:]))
    choices = {j:Counter() for j,p in enumerate(positions) if 0<p<len(nodes)-1}
    original_edges = Counter(zip(nodes,nodes[1:]))
    for ids in permutations(range(len(breaks))):
        assembled = list(nodes[:positions[0]+1])
        joins = [positions[0]]
        for idx in ids:
            lo,hi = breaks[idx]
            assembled.extend(nodes[lo+1:hi+1])
            joins.append(len(assembled)-1)
        assembled.extend(nodes[positions[-1]+1:])
        assert Counter(zip(assembled,assembled[1:])) == original_edges
        for j, counts in choices.items():
            point = joins[j]
            counts[category(*assembled[point-1:point+2])] += 1
    return {positions[j]:tuple(Fraction(c[k],c.total()) for k in range(4)) for j,c in choices.items()}


def qualify():
    checked = 0
    alphabet = ("abacd","abaed","fgklmn","tabqy")
    for length in range(3,7):
        for nodes in product(alphabet,repeat=length):
            rows = [dict(word=v,locus="owned.1",i=j+1) for j,v in enumerate(nodes)]
            p = tape(rows,False)["observations"]
            assert p == tape(rows,True)["observations"]
            for b in set(nodes):
                locations = [i for i,a in enumerate(nodes) if a==b]
                for j,want in brute(nodes,b,locations).items():
                    counts = p[j-1][1:]
                    assert tuple(Fraction(c,sum(counts)) for c in counts) == want
                    checked += 1
    return checked


def fixture():
    role_of = floor.grouped.prior.whole.prior.prefix.role
    mapping = dict(zip("abcdefghijklmnopqrstuvwxyz", ("A"+c for c in "123456789abcdefghijklmnopq"), strict=True))
    seen = Counter()
    families = ("abacd","abaed","abacd","abaed","abacd","taustls","taustls","taustls","taustls","taustls")
    pattern = tuple(word for a in families for word in (a,"fgklmn"))
    for row, split, folds in passage.inherited.fixture():
        tokens, units, spans = (row[k].copy() for k in ("tokens", "units", "spans"))
        page_id = row["locus_id"].rsplit(".", 1)[0]
        for i in range(1, len(tokens)):
            key = row["source"], page_id, role_of(i, len(tokens))
            w = pattern[seen[key] % len(pattern)]
            seen[key] += 1
            c = [mapping[k] for k in w]
            tokens[i], units[i] = w, c
            spans[i] = [dict(start=j,end=j+1,code=x,rule_line=1) for j,x in enumerate(c)]
        yield row | dict(tokens=tokens, units=units, spans=spans), split, folds


def owned():
    folder = OUT + "/owned/" + str(time.time_ns())
    base.write(folder + "/started.json", dict(source_payload_reads=0, protected_payload_reads=0))
    try:
        count = qualify()
        p = folder + "/invented.jsonl.gz"
        with gzip.open(ROOT/p, "xb") as stream:
            for row, split, folds in fixture():
                stream.write(encode(row))
        digest = base.sha(p)
        run_once(p,digest,split,folds,folder,False,"0"*40,True)
        floor.verify_producer_receipt(folder,"0"*40,p)
        receipt = run_once(p,digest,split,folds,folder,True,"0"*40,True)
        assert receipt["status"] == "AUDIT_PASS" and receipt["outcome"] == "BOTH_LEXICAL_EXCESS_AT_EXACT_WORD_PAIRS"
        result = base.readgz(folder+"/producer.json.gz")
        assert all(v["panels"]["EXACT"]["observed"] and v["panels"]["DISTINCT_ONE"]["observed"]
                   for v in result["views"].values())
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(
            error_type=type(error).__name__,error=str(error),
            source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0, complete=receipt, exact_word_join_checks=count,
        planted="Excess of the union of exact and one-sign returns despite identical directed word pair counts"))
    print(folder+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    path,digest=next(iter(SOURCE.items()))
    if audit:
        floor.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
