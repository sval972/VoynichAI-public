"""Compare shape agreements at the same word around recorded line boundaries."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2159 as previous

base, page, encode, markers = previous.base, previous.page, previous.encode, previous.markers
whole, memory = previous.whole, previous.memory
SOURCE, VIEWS, HARD_SECONDS = previous.SOURCE, previous.VIEWS, previous.HARD_SECONDS
OUT = "results/E2166"
REG = "data/metadata/E2166_registration.json"
PROTOCOL = "experiments/E2166_LINE_BOUNDARY_SHAPE_CONTRAST_PROTOCOL.md"
CODE = "tools/E2166.py"
PANELS = ("ALL", "LEFT_INSIDE", "RIGHT_INSIDE", "ONE_OTHER_LINE")
METRICS = ("SHAPE", "WIDTH", "EXACT")
EFFECTS = ("NEAR", "FAR", "DROP")
MARGIN = F(5, 1000)


def properties(word):
    return (len(word), *memory.flags(word)), len(word), word


def measure(center, candidates, audit):
    if audit:
        tests = [tuple(a == b for a, b in zip(properties(center), properties(w), strict=True))
                 for w in candidates]
        return tuple(sum(hit << i for i, hit in enumerate(row)) for row in zip(*tests, strict=True))
    marker = properties(center)
    masks = [0, 0, 0]
    for i, word in enumerate(candidates):
        for metric, actual in enumerate(properties(word)):
            masks[metric] |= (actual == marker[metric]) << i
    return tuple(masks)


def page_anchors(rows, audit):
    role_tapes = defaultdict(list)
    for r in rows:
        role_tapes[r["role"]].append(r)
    proof = sha256()
    result = {}
    for role, tape in sorted(role_tapes.items()):
        by_panel = {p: Counter() for p in PANELS}
        eligibility = Counter()
        for i in range(3, len(tape) - 3):
            anchor = tape[i]
            locus = anchor["locus"]
            if audit:
                inside = [[d for d in (-1, 1) if tape[i + d * span]["locus"] == locus]
                          for span in (1, 3)]
                if len(inside[0]) != 1 or inside[0] != inside[1]:
                    eligibility["LINE_GEOMETRY_MISS"] += 1
                    continue
                direction = inside[0][0]
            else:
                left = tape[i - 1]["locus"] == locus
                right = tape[i + 1]["locus"] == locus
                if left == right:
                    eligibility["LINE_GEOMETRY_MISS"] += 1
                    continue
                direction = 1 if right else -1
                if tape[i + 3 * direction]["locus"] != locus or tape[i - 3 * direction]["locus"] == locus:
                    eligibility["LINE_GEOMETRY_MISS"] += 1
                    continue
            targets = [tape[i + direction * off] for off in (1, -1, 3, -3)]
            assert targets[0]["locus"] == targets[2]["locus"] == locus
            assert targets[1]["locus"] != locus and targets[3]["locus"] != locus
            masks = measure(anchor["word"], [x["word"] for x in targets], audit)
            by_panel["ALL"][masks] += 1
            by_panel["LEFT_INSIDE" if direction < 0 else "RIGHT_INSIDE"][masks] += 1
            if targets[1]["locus"] == targets[3]["locus"]:
                by_panel["ONE_OTHER_LINE"][masks] += 1
            eligibility["ADMITTED"] += 1
            proof.update(encode([locus, anchor["source_line_start"], anchor["i"],
                                 direction, [(r["locus"], r["i"]) for r in targets], masks]))
        assert sum(eligibility.values()) == max(0, len(tape) - 6)
        result[role] = dict(words=len(tape), eligibility=dict(eligibility),
                            panels={p: [[list(k), n] for k,n in sorted(v.items())] for p,v in by_panel.items()})
    return dict(roles=result, anchor_sha256=proof.hexdigest())


def effect_values(mask):
    bits = [(mask >> i) & 1 for i in range(4)]
    near, far = bits[0] - bits[1], bits[2] - bits[3]
    return bits, (near, far, near - far)


def assess(ledger, panel, seed, audit):
    grouped = {}
    for g, pages in ledger.items():
        counts = Counter()
        for p in pages.values():
            for role in p["roles"].values():
                for masks, n in role["panels"][panel]:
                    counts[tuple(masks)] += n
        if counts:
            grouped[g] = counts
    n = sum(v.total() for v in grouped.values())
    g = len(grouped)
    thresholds = (500, 20, 40, 12) if panel == "ALL" else (200, 15, 24, 10)
    result = {}
    for j, metric in enumerate(METRICS):
        effect = {}
        reports = {}
        for group, counts in grouped.items():
            bits, contrast, variable = [0]*4, [0]*3, [0]*3
            for key, k in counts.items():
                candidates, deltas = effect_values(key[j])
                for x, a in enumerate(candidates):
                    bits[x] += k * a
                for x, a in enumerate(deltas):
                    contrast[x] += k * a
                variable[0] += k * int(deltas[0] != 0)
                variable[1] += k * int(deltas[1] != 0)
                variable[2] += k * int(deltas[0] != 0 or deltas[1] != 0)
            reports[group] = counts.total(), bits, contrast, variable
        counts = [sum(r[1][i] for r in reports.values()) for i in range(4)]
        rates = [fsum(r[1][i] / r[0] for r in reports.values()) / g for i in range(4)] if g else None
        for k, label in enumerate(EFFECTS):
            n_var = sum(r[3][k] for r in reports.values())
            g_var = sum(r[3][k] > 0 for r in reports.values())
            supported = all(x >= y for x, y in zip((n, g, n_var, g_var), thresholds, strict=True))
            values = {group: F(r[2][k], r[0]) for group, r in reports.items()}
            effect[label] = dict(support=dict(anchors=n, groups=g, variable=n_var,
                                 variable_groups=g_var, passes=supported),
                                 test=memory.infer(values, seed+10*j+k, audit, MARGIN) if supported
                                 else dict(status="UNASSESSABLE"))
        result[metric] = dict(counts=counts, rates=rates, effects=effect)
    return result


def verdict(views):
    status = [[v["panels"]["ALL"]["SHAPE"]["effects"][label]["test"]["status"] for label in EFFECTS]
              for v in views.values()]
    if any("UNASSESSABLE" in s for s in status):
        return "UNASSESSABLE_PRIMARY"
    if all(a == c == "POSITIVE" and b != "NEGATIVE" for a,b,c in status):
        return "CONTRACTING_LINE_DIFFERENCE"
    if all(a == b == "POSITIVE" and c == "EQUIVALENT" for a,b,c in status):
        return "SUSTAINED_LINE_DIFFERENCE"
    if all(a == b == c == "EQUIVALENT" for a,b,c in status):
        return "PRACTICALLY_EQUIVALENT"
    if all(a == "POSITIVE" for a,_,_ in status):
        return "NEAR_LINE_DIFFERENCE_TIMING_OPEN"
    return "OPEN_OR_MIXED"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for i, witness in enumerate(VIEWS):
        rows = whole.project(entries[witness], audit, budget)
        assert len(rows) == (5000,12676)[i]
        groups = defaultdict(lambda: defaultdict(list))
        for r in rows:
            groups[r["group"]][r["page"]].append(r)
        ledger = {}
        for g,p in sorted(groups.items()):
            ledger[g] = {k: page_anchors(rs,audit) for k,rs in sorted(p.items())}
            checkpoint(dict(stage="GROUP_COMPLETE",view=witness,group=g,pages=len(p)))
        panels = {p: assess(ledger,p,2166000+1000*i+100*j,audit) for j,p in enumerate(PANELS)}
        views[witness] = dict(words=len(rows),ledger=ledger,panels=panels)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from itertools import permutations
    B = (F(1, 5), F(1, 2), F(3, 10))
    rates = (F(0), F(1, 5), F(1, 2))
    for anchor, s, d in product(range(3), rates, rates):
        K = [[s*int(i == j)+(1-s)*B[j] for j in range(3)] for i in range(3)]
        for i,j in product(range(3),repeat=2):
            assert B[i]*K[i][j] == B[j]*K[j][i]
        row = [F(int(anchor==j)) for j in range(3)]
        gaps = []
        for lag in range(1,4):
            row = [sum(row[i]*K[i][j] for i in range(3)) for j in range(3)]
            assert row[anchor] == B[anchor]+s**lag*(1-B[anchor])
            gaps.append(row[anchor]-B[anchor])
        assert 0<=gaps[2]<=gaps[0] and (gaps[2]<gaps[0])==(s>0)
        line = [((1-d)*B[j]+d*int(anchor==j)) for j in range(3)]
        assert sum(line)==1 and line[anchor]-B[anchor]==d*(1-B[anchor])
    words = ("day","day","day", "abc","abc","abc","abd")
    lines = (0,0,0,1,1,1,1)
    rows = tuple(dict(locus=n,role="I",word=w,i=i,source_line_start=n)
                 for i,(w,n) in enumerate(zip(words,lines,strict=True)))
    for tape, expected in ((rows,"RIGHT_INSIDE"),(list(reversed(rows)),"LEFT_INSIDE")):
        case = [page_anchors(tape,a)["roles"]["I"] for a in (False,True)]
        assert case[0]==case[1] and case[0]["eligibility"]=={"ADMITTED":1}
        assert case[0]["panels"]["ALL"]==case[0]["panels"][expected]==[[[5,15,1],1]]
    for order in permutations((3,4,5,6)):
        # A symmetric all-hit or no-hit mask has no signed effect in any order.
        assert effect_values(sum((x >= 3) << i for i,x in enumerate(order)))[1]==(0,0,0)


def owned_records():
    current = defaultdict(Counter)
    for row,split,folds in whole.fixture():
        tokens,units,spans = (row[k].copy() for k in ("tokens","units","spans"))
        page = row["locus_id"].rsplit(".",1)[0]
        per_page = current[row["view"],page]
        line = per_page.total()
        per_page[row["locus_id"]] += 1
        positions = defaultdict(list)
        for i in range(1,len(tokens)):
            positions[whole.prior.prefix.role(i,len(tokens))].append(i)
        for indexes in positions.values():
            for j,i in enumerate(indexes):
                width = 3 + line*3
                if row["source"]=="ZL" and line % 3 and len(indexes)>=4:
                    if j>=len(indexes)-2:
                        width += 2
                    elif j>=2:
                        width += 1
                tokens[i] = "a"*width
                units[i] = ["A1"]*width
                spans[i] = [dict(start=k,end=k+1,code="A1",rule_line=1) for k in range(width)]
        yield row | dict(tokens=tokens,units=units,spans=spans),split,folds


def verify_producer_receipt(out, freeze, expected_path):
    previous.verify_producer_receipt(out, freeze, expected_path)


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 8 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        for witness,expected in zip(VIEWS,(("POSITIVE","POSITIVE","POSITIVE"),
                                            ("POSITIVE","POSITIVE","EQUIVALENT")),strict=True):
            shape = result["views"][witness]["panels"]["ALL"]["SHAPE"]["effects"]
            assert tuple(shape[k]["test"]["status"] for k in EFFECTS)==expected
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact stationary, contracting and stable line forecasts",
                     "both anchor orientations and line index guards",
                     "full planted shrinking and constant differences",
                     "independent full qualification and unchanged role tapes"]))
    print(out + "/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT, freeze, next(iter(SOURCE)))
    result = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
