"""Test the rate-free relative enrichment bound of anchor-containing redraw."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import exp2, fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2096 as memory

allocation, grouped = memory.allocation, memory.grouped
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
spelling = grouped.spelling
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2101"
REG = "data/metadata/E2101_registration.json"
PROTOCOL = "experiments/E2101_RELATIVE_REUSE_BOUND_PROTOCOL.md"
CODE = "tools/E2101.py"
HARD_SECONDS = 240
REFERENCES = ("TYPED2","GROUP2")
SCOPES = ("ALL","WITHIN_LINE")
MARGIN = F(2,1000)


def fitted(rows, cap, audit, budget):
    score, _, evidence = allocation.fitted_laws(rows,cap,audit,budget)

    @lru_cache(maxsize=20000)
    def q(word, role):
        values, unseen, _, _ = score(word,role)
        assert unseen == 0
        return exp2(values[2]),exp2(values[1])
    return q, evidence


def weight(repeat, nearby):
    assert repeat > 0. and nearby > 0.
    return nearby/(repeat+nearby)


def residual(repeat, variant, ratio, audit):
    assert repeat in (0,1) and variant in (0,1) and repeat+variant<=1 and 0.<ratio<1.
    if audit:
        return (1.-ratio)*variant - ratio*repeat
    return variant - ratio*(repeat+variant)


def pairs(rows, audit):
    if audit:
        tapes = defaultdict(list)
        for r in rows:
            tapes[r["page"],r["role"]].append(r)
        for words in tapes.values():
            yield from zip(words,words[1:])
    else:
        previous = {}
        for r in rows:
            key = r["page"],r["role"]
            if key in previous:
                yield previous[key],r
            previous[key]=r


def group_record(rows, q, stock, variants, audit, budget):
    @lru_cache(maxsize=10000)
    def bound(word, role):
        options = variants(word)
        if not options:
            return options, ()
        exact = q(word,role)
        variant = [fsum(q(v,role)[j] for v in options) for j in range(len(REFERENCES))]
        return options, tuple((a,b,weight(a,b)) for a,b in zip(exact,variant,strict=True))

    values = defaultdict(list)
    ledger = dict(earlier=0,unknown_anchor=0,no_candidate=0)
    proof = sha256()
    # The independent route constructs each tape first. Restore the
    # canonical source ordering for the receipt so only physics changes count.
    locations = {(r["locus"],r["i"]):i for i,r in enumerate(rows)}
    assert len(locations)==len(rows)
    for i,(old,r) in enumerate(sorted(pairs(rows,audit),key=lambda d:locations[d[1]["locus"],d[1]["i"]])):
        if i%256==0:
            budget()
        ledger["earlier"]+=1
        a,w,role=old["word"],r["word"],r["role"]
        if a not in stock:
            ledger["unknown_anchor"]+=1
            continue
        options, masses = bound(a,role)
        if not options:
            ledger["no_candidate"]+=1
            continue
        echo, edit = int(a==w),int(w in options)
        row = [echo,edit,masses]
        values["ALL"].append(row)
        inside=old["locus"]==r["locus"] and old["i"]+1==r["i"]
        if inside:
            values["WITHIN_LINE"].append(row)
        proof.update(encode([r["locus"],r["i"],old["locus"],old["i"],role,len(options),inside,
                             sha256(encode([a,w])).hexdigest(),echo,edit]))
    output={}
    for scope in SCOPES:
        bundle=values[scope]
        sums={}
        for j,name in enumerate(REFERENCES):
            scores=[residual(e,v,p[j][2],audit) for e,v,p in bundle]
            sums[name]=dict(effect_sum=fsum(scores),
                            expected_repeat=fsum(p[j][0] for _,_,p in bundle),
                            expected_variant=fsum(p[j][1] for _,_,p in bundle),
                            baseline_variant_part=fsum(p[j][2] for _,_,p in bundle),
                            reference_variant_given_event=fsum(p[j][2]*(e+v) for e,v,p in bundle))
        output[scope]=dict(n=len(bundle),repeat=sum(r[0] for r in bundle),variant=sum(r[1] for r in bundle),sums=sums)
    assert ledger["earlier"]==ledger["unknown_anchor"]+ledger["no_candidate"]+output["ALL"]["n"]
    return dict(all_words=len(rows),roster=ledger,scopes=output,identity_sha256=proof.hexdigest())


def assess(book, scope, seed, audit):
    data={g:r["scopes"][scope] for g,r in book.items() if r["scopes"][scope]["n"]}
    n=sum(r["n"] for r in data.values())
    repeat=sum(r["repeat"] for r in data.values())
    variant=sum(r["variant"] for r in data.values())
    event_groups=sum(r["repeat"]+r["variant"]>0 for r in data.values())
    passes=n>=500 and len(data)>=20 and repeat+variant>=35 and event_groups>=12 and min(repeat,variant)>=10
    result=dict(support=dict(slots=n,groups=len(data),repeat=repeat,variant=variant,
                            event_groups=event_groups,passes=passes),tests={})
    for i,name in enumerate(REFERENCES):
        row=dict(status="UNASSESSABLE")
        if passes:
            row=memory.infer({g:d["sums"][name]["effect_sum"]/d["n"] for g,d in data.items()},seed+i,audit,MARGIN)
        if data:
            row["observed_rate"]=[fsum(r[k]/r["n"] for r in data.values())/len(data) for k in ("repeat","variant")]
            row["reference_rate"]=[fsum(r["sums"][name][k]/r["n"] for r in data.values())/len(data)
                                   for k in ("expected_repeat","expected_variant")]
            row["baseline_variant_part_mean"]=fsum(r["sums"][name]["baseline_variant_part"]/r["n"]
                                                   for r in data.values())/len(data)
        result["tests"][name]=row
    return result


def verdict(views):
    pairs=[v["panels"]["ALL"]["tests"][name]["status"] for v in views.values() for name in REFERENCES]
    if all(s=="POSITIVE" for s in pairs):
        return "VARIANTS_EXCEED_REDRAW_BOUND"
    if all(s=="NEGATIVE" for s in pairs):
        return "REPEAT_ENRICHMENT_AND_SHAPE_ONLY_REJECTED"
    if all(s=="EQUIVALENT" for s in pairs):
        return "PRACTICAL_PARITY"
    return "UNASSESSABLE" if "UNASSESSABLE" in pairs else "OPEN"

def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    original = grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=original[v]
        assert len(rows)==(5000,12676)[vi]
        cap=max(len(r["word"]) for r in rows)
        ids=sorted({r["fold"] for r in rows})
        assert len(ids)==5
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book, receipts = {}, {}
        for h in ids:
            build=[r for r in rows if r["fold"]!=h]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==h}
            assert train and held and not train&held and train|held==set(groups)
            score, evidence=fitted(build,cap,audit,budget)
            stock={r["word"] for r in build}
            variants=memory.neighbors(stock,audit)
            receipts[str(h)] = dict(train=sorted(train),held=sorted(held),train_slots=len(build),base=evidence,
                                    stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=group_record(groups[g],score,stock,variants,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["scopes"]["ALL"]["n"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2101000+1000*vi+100*j,audit) for j,p in enumerate(SCOPES)},
                      ledger=book,fits=receipts,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from itertools import product

    q=(F(2,10),F(3,10),F(1,10),F(4,10))
    near={1,2}
    exact, variants=q[0],sum(q[i] for i in near)
    ratio=variants/(exact+variants)
    family=tuple({0}|{i for i, take in enumerate(s,1) if take} for s in product((False,True),repeat=3))
    parts=[]
    for members in family:
        p=tuple(q[i]/sum(q[j] for j in members) if i in members else F(0) for i in range(4))
        assert sum(p)==1
        parts.append(p)
        assert sum(p[i] for i in near)-ratio*(p[0]+sum(p[i] for i in near))<=0
    arbitrary=tuple((q[i]+parts[0][i]+2*parts[3][i]+parts[-1][i])/5 for i in range(4))
    assert sum(arbitrary)==1
    assert sum(arbitrary[i] for i in near)-ratio*(arbitrary[0]+sum(arbitrary[i] for i in near))<0
    assert variants-ratio*(exact+variants)==0
    assert 1-ratio>0 and -ratio<0
    for a in (False,True):
        assert abs(residual(1,0,float(ratio),a)+float(ratio))<1e-14
        assert abs(residual(0,1,float(ratio),a)-float(1-ratio))<1e-14
        assert assess({},"ALL",42,a)["tests"]["GROUP2"]["status"]=="UNASSESSABLE"
        fake=dict(n=50,repeat=1,variant=4,sums={k:dict(effect_sum=4.-5*float(ratio),expected_repeat=.5,
                  expected_variant=1.,baseline_variant_part=50*float(ratio),
                  reference_variant_given_event=5*float(ratio)) for k in REFERENCES})
        toy={str(j):dict(scopes={"ALL":fake}) for j in range(22)}
        result=assess(toy,"ALL",42,a)
        assert all(result["tests"][k]["status"]=="POSITIVE" for k in REFERENCES)
    scopes={"ALL":{"tests":{k:{"status":"POSITIVE"} for k in REFERENCES}}}
    assert verdict({"z":{"panels":scopes},"i":{"panels":scopes}})=="VARIANTS_EXCEED_REDRAW_BOUND"


def verify_producer_receipt(out, freeze, expected_path):
    spelling.verify_producer_receipt(out, freeze, expected_path)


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


def event_records():
    words = ("abc", "dbc", "dbc")
    encoded = (
        [{"start":0,"end":2,"code":"Z7","rule_line":1},{"start":2,"end":3,"code":"A3","rule_line":1}],
        [{"start":0,"end":1,"code":"A4","rule_line":1},{"start":1,"end":2,"code":"A2","rule_line":1},
         {"start":2,"end":3,"code":"A3","rule_line":1}],
    )
    for row, split, folds in grouped.owned_records():
        if len(row["tokens"]) >= 6:
            tokens = list(row["tokens"])
            units = list(row["units"])
            spans = list(row["spans"])
            for i, word in enumerate(words,2):
                pattern = encoded[word[0] == "d"]
                tokens[i] = word
                units[i] = [part["code"] for part in pattern]
                spans[i] = pattern
            row = row | dict(tokens=tokens, units=units, spans=spans)
        yield row, split, folds


def owned(planted=False):
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0, planted_events=planted))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            records = event_records() if planted else grouped.owned_records()
            for r, split, folds in records:
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(v["panels"]["ALL"]["support"]["groups"]>=20 and v["panels"]["ALL"]["support"]["slots"]>=500
                   for v in result["views"].values())
        if planted:
            assert all(v["panels"]["ALL"]["support"]["passes"] for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["all exact finite partitions and known direction controls", "exact support-gate responses",
                     "both full-volume disjoint fit and literal predecessor parsing routes"]))
    print(out + "/qualification.json")


def main():
    if sys.argv[1:] in (["--owned"], ["--owned-event"]):
        owned("--owned-event" in sys.argv)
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
