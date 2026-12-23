"""Test ordinary neighbor agreement of near spellings at exact matched shapes."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import groupby, permutations
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2166 as previous

base, page, encode, markers = previous.base, previous.page, previous.encode, previous.markers
whole, memory = previous.whole, previous.memory
SOURCE, VIEWS, HARD_SECONDS = previous.SOURCE, previous.VIEWS, previous.HARD_SECONDS
OUT = "results/E2167"
REG = "data/metadata/E2167_registration.json"
PROTOCOL = "experiments/E2167_MATCHED_NEAR_FORM_CONTEXT_PROTOCOL.md"
CODE = "tools/E2167.py"
PANELS = ("ALL", "LEFT", "RIGHT", "SAME_SLOT")
COMPARISONS = ("NEAR_CENTER", "EXACT_CENTER")
METRICS = ("SIGN", "WORD")
MARGIN = F(1, 100)


def shape(word):
    return len(word), *memory.flags(word)


def family(a, b, audit):
    if audit:
        return min(2, sum(x != y for x, y in zip(a, b, strict=True)))
    if a == b:
        return 0
    misfit = (x for x, y in zip(a, b, strict=True) if x != y)
    next(misfit)
    return 1 if next(misfit, None) is None else 2


def near_rank(gap):
    assert gap
    if gap < 0:
        return -1 if gap >= -2 else -2
    return 1 if gap <= 2 else 2


def opportunities(rows, audit):
    line_keys = sorted({(r["source_line_start"], r["locus"]) for r in rows})
    rank = {l: i for i, (_, l) in enumerate(line_keys)}
    assert len(rank) == len(line_keys)
    by_slot = {(r["locus"], r["i"]): r for r in rows}
    records = []
    for r in rows:
        for side in (-1, 1):
            other = by_slot.get((r["locus"], r["i"] + side))
            if other is None:
                continue
            key = (side, r["role"], other["role"], shape(r["word"]), shape(other["word"]))
            record = (rank[r["locus"]], r["i"], r["word"], other["word"])
            records.append((key, record))
    if audit:
        ordered = sorted(records)
        return {k: [r for _, r in values] for k, values in groupby(ordered, key=lambda x: x[0])}
    grouped = defaultdict(list)
    for k, r in records:
        grouped[k].append(r)
    return {k: sorted(rs) for k, rs in grouped.items()}


def make_case(width, table):
    row = [width]
    for k in range(3):
        scores = table[k]
        row.extend((len(scores), sum(scores), sum(x == width for x in scores)))
    return tuple(row)


def page_ledger(rows, audit, budget):
    records = opportunities(rows, audit)
    outcomes = {p: Counter() for p in PANELS}
    exposures = Counter()
    proof = sha256()
    for key, group in sorted(records.items()):
        side, _, _, _, con_shape = key
        side_label = "LEFT" if side < 0 else "RIGHT"
        width = con_shape[0]
        exposures[f"{side_label}_ANCHORS"] += len(group)
        for line, slot, center, context in group:
            available = defaultdict(lambda: (defaultdict(list), defaultdict(list)))
            donor_ids = defaultdict(list)
            for d_line, d_slot, d_center, d_context in group:
                if line == d_line:
                    continue
                order = near_rank(d_line - line)
                tier = family(center, d_center, audit)
                score = sum(x == y for x, y in zip(context, d_context, strict=True))
                assert 0 <= score <= width
                both, offset = available[order]
                both[tier].append(score)
                if slot == d_slot:
                    offset[tier].append(score)
                donor_ids[order].append((d_line, d_slot, tier))
            for offset, (all_donors, same_slot) in sorted(available.items()):
                a = make_case(width, all_donors)
                c = make_case(width, same_slot)
                outcomes["ALL"][a] += 1
                outcomes[side_label][a] += 1
                if any(c[i] for i in (1,4,7)):
                    outcomes["SAME_SLOT"][c] += 1
                exposures["NONEMPTY_STRATA"] += 1
                proof.update(encode([key, line, slot, offset, donor_ids[offset], a, c]))
        budget()
    return dict(words=len(rows),census=dict(exposures),identity_sha256=proof.hexdigest(),
                panels={p:[[list(k),n] for k,n in sorted(v.items())] for p,v in outcomes.items()})


def group_events(pages, panel, comparison, metric):
    out = Counter()
    x_total, y_total = F(0), F(0)
    related = (4 if comparison == "NEAR_CENTER" else 1)
    offset = 1 if metric == "SIGN" else 2
    for page in pages.values():
        for row, multiplicity in page["panels"][panel]:
            width = row[0] if metric == "SIGN" else 1
            n, far = row[related], row[7]
            out["strata"] += multiplicity
            if not (n and far):
                out["missing_related" if not n else "missing_other"] += multiplicity
                continue
            similarity, comparison_value = F(row[related+offset], n*width), F(row[7+offset], far*width)
            x_total += similarity * multiplicity
            y_total += comparison_value * multiplicity
            out["balanced"] += multiplicity
            out["variable"] += multiplicity * int(similarity != comparison_value)
            out["related_donors"] += n * multiplicity
            out["other_donors"] += far * multiplicity
    return out, x_total, y_total


def assess(ledger, panel, seed, audit):
    limits = (120,18,40,12) if panel=="ALL" else (75,15,24,10)
    tests = {}
    for i, comparison in enumerate(COMPARISONS):
        tests[comparison] = {}
        for j, metric in enumerate(METRICS):
            base = {g:group_events(pages,panel,comparison,metric) for g,pages in ledger.items()}
            kept = {g:r for g,r in base.items() if r[0]["balanced"]}
            combined = Counter()
            for counts,_,_ in base.values():
                combined.update(counts)
            support = (combined["balanced"],len(kept),combined["variable"],
                       sum(r[0]["variable"]>0 for r in kept.values()))
            rates = [fsum(r[k]/r[0]["balanced"] for r in kept.values())/len(kept) for k in (1,2)] if kept else None
            ready = all(x>=y for x,y in zip(support,limits,strict=True))
            effects = {g:(n-o)/r["balanced"] for g,(r,n,o) in kept.items()}
            tests[comparison][metric] = dict(counts=dict(combined),rates=rates,
                support=dict(balanced=support[0],groups=support[1],variable=support[2],
                             variable_groups=support[3],passes=ready),
                test=memory.infer(effects,seed+10*i+j,audit,MARGIN) if ready else dict(status="UNASSESSABLE"))
    return tests


def verdict(views):
    status=[v["panels"]["ALL"]["NEAR_CENTER"]["SIGN"]["test"]["status"] for v in views.values()]
    if "UNASSESSABLE" in status:
        return "UNASSESSABLE_PRIMARY"
    if len(set(status))>1:
        return "OPEN_OR_MIXED"
    return {"POSITIVE":"NEAR_CONTEXT_EXCESS","NEGATIVE":"NEAR_CONTEXT_DEFICIT",
            "EQUIVALENT":"PRACTICALLY_EQUIVALENT"}.get(status[0],"OPEN_OR_MIXED")


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    out={}
    for i,v in enumerate(VIEWS):
        rows=whole.project(entries[v],audit,budget)
        assert len(rows)==(5000,12676)[i]
        groups=defaultdict(lambda: defaultdict(list))
        for r in rows:
            groups[r["group"]][r["page"]].append(r)
        ledger={}
        for g,pages in sorted(groups.items()):
            ledger[g]={p:page_ledger(rs,audit,budget) for p,rs in sorted(pages.items())}
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(pages)))
        out[v]=dict(words=len(rows),ledger=ledger,
                    panels={p:assess(ledger,p,2167000+1000*i+100*j,audit) for j,p in enumerate(PANELS)})
    return dict(outcome=verdict(out),views=out,source_policy_counts=policy,protected_access=False)


def qualify():
    q0,q1=(F(3,4),F(1,4)),(F(1,5),F(4,5))
    avg=tuple((a+b)/2 for a,b in zip(q0,q1,strict=True))
    same=sum(a*a+b*b for a,b in zip(q0,q1,strict=True))/2
    other=sum(a*a for a in avg)
    assert same-other==sum((a-b)**2 for a,b in zip(q0,q1,strict=True))/4>0
    slots=("ab","ac","ab","bb")
    for i,j in ((0,1),(1,3),(0,3)):
        statistic=sum(sum(a==b for a,b in zip(x[i],x[j],strict=True)) for x in permutations(slots))
        assert statistic==24
    assert [family("ab",w,False) for w in ("ab","ac","zz")]==[0,1,2]
    assert all(family("ab",w,False)==family("ab",w,True) for w in ("ab","ac","zz"))
    assert [near_rank(n) for n in (-5,-2,1,6)]==[-2,-1,1,2]


def owned_records():
    lines=Counter()
    centers=("abc","abd","lll","llr")
    neighbors=("mnkp","xxsz")
    alphabet="abcdefghijklmnopqrstuvwxyz"
    literal=dict(zip(alphabet,("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in whole.fixture():
        page=row["locus_id"].rsplit(".",1)[0]
        key=row["view"],page
        i=lines[key]%len(centers)
        lines[key]+=1
        ctx=neighbors[i//2 if row["source"]=="ZL" else i%2]
        tokens,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        for j in range(1,len(tokens)):
            word=centers[i] if j%2 else ctx
            tokens[j]=word
            units[j]=[literal[c] for c in word]
            spans[j]=[dict(start=start,end=start+1,code=c,rule_line=1) for start,c in enumerate(units[j])]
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
        for witness,expected in zip(VIEWS,("POSITIVE","NEGATIVE"),strict=True):
            panel = result["views"][witness]["panels"]["ALL"]["NEAR_CENTER"]["SIGN"]
            assert panel["test"]["status"]==expected
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact stock-exchange and latent variance controls",
           "both full planted near and anti-near context cases","independent same-role grouping paths"]))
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
