"""Compare exclusive literal and canonical edit enrichment under fitted role probabilities."""
from collections import defaultdict, Counter
from fractions import Fraction
from math import fsum
from functools import lru_cache
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2119 as cuts, E2117 as ordered, E2101 as baseline, E2123 as local_stock

fixed, grouped, memory = cuts.fixed, cuts.grouped, cuts.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
OUT = "results/E2126"
REG = "data/metadata/E2126_registration.json"
PROTOCOL = "experiments/E2126_EXCLUSIVE_EDIT_ENRICHMENT_PROTOCOL.md"
CODE = "tools/E2126.py"
PANELS = {"NEAR": (200, 15, 30, 10), "LATER": (200, 15, 30, 10), "SAME_LINE": (150, 15, 20, 8)}
REFERENCES = ("TYPED2", "GROUP2")
EVENTS = ("CANONICAL_ONLY", "TYPED_ONLY", "SHARED", "EXACT", "OTHER")
CONTRASTS = ("COMPOSITION", "CANONICAL_EXCESS", "TYPED_EXCESS", "EXCLUSIVE_EXCESS", "REPEAT_EXCESS")
MARGIN = .005


def neighbor_map(forms, audit):
    """Return distinct one-edit words for known typed or canonical sequences."""
    by_sequence = {sequence: word for word,sequence in forms.items()}
    assert len(by_sequence) == len(forms) and all(by_sequence)
    longer = defaultdict(set)
    if audit:
        substitutions = defaultdict(set)
        for sequence, word in by_sequence.items():
            for i in range(len(sequence)):
                rest = sequence[:i] + sequence[i+1:]
                longer[rest].add(word)
                substitutions[i,rest].add(word)

        def neighbors(word):
            sequence = forms[word]
            result = set(longer[sequence])
            for i in range(len(sequence)):
                rest = sequence[:i] + sequence[i+1:]
                result.update(substitutions[i,rest])
                if rest in by_sequence:
                    result.add(by_sequence[rest])
            result.discard(word)
            return result

    else:
        alphabet = sorted({sign for sequence in by_sequence for sign in sequence})

        def neighbors(word):
            sequence = forms[word]
            candidates = set()
            for i in range(len(sequence)+1):
                prefix = sequence[:i]
                suffix = sequence[i:]
                candidates.update(prefix+(c,)+suffix for c in alphabet)
                if suffix:
                    candidates.add(prefix+suffix[1:])
                    candidates.update(prefix+(c,)+suffix[1:] for c in alphabet if c!=suffix[0])
            return {by_sequence[x] for x in candidates if x in by_sequence}

    return neighbors


def fit(rows, audit, budget):
    q, parent = baseline.fitted(rows,max(len(r["word"]) for r in rows),audit,budget)
    roles = defaultdict(dict)
    for r in rows:
        word, units = r["word"], r["units"]
        assert roles[r["role"]].setdefault(word,units)==units
    models, evidence = {}, {}
    for role, mapping in sorted(roles.items()):
        forms = {w:mapping[w] for w in sorted(mapping)}
        weights = {w:q(w,role) for w in forms}
        norms = [fsum(z[j] for z in weights.values()) for j in range(len(REFERENCES))]
        assert all(0.<n<=1.+1e-10 for n in norms)
        conditioned = {w:tuple(x/n for x,n in zip(prob,norms,strict=True)) for w,prob in weights.items()}
        typed = neighbor_map({w:tuple(w) for w in forms},audit)
        canonical = neighbor_map(forms,audit)
        models[role] = (conditioned, typed, canonical)
        evidence[role] = dict(known_types=len(forms), known_masses=norms,
                              mapping_sha256=sha256(encode(forms)).hexdigest())
        budget()

    @lru_cache(maxsize=18000)
    def structure(role, word):
        weights, typed, canonical = models[role]
        raw, grouped_variants = typed(word), canonical(word)
        assert word not in raw and word not in grouped_variants
        a,b = grouped_variants-raw, raw-grouped_variants
        if not a or not b:
            return int(bool(a)), int(bool(b)), None
        lanes = []
        for j in range(len(REFERENCES)):
            pa,pb = (fsum(weights[w][j] for w in sorted(options)) for options in (a,b))
            repeat = weights[word][j]
            assert min(pa,pb,repeat)>0 and pa+pb+repeat<=1.+1e-10
            lanes.append((pa,pb,repeat))
        return 1,1,(a,b,raw & grouped_variants,lanes)

    return (models,structure), dict(role_stock=evidence,parent_fit=parent)


def score(kind, q_a, q_b, q_repeat, audit):
    a,b,echo = (int(kind==name) for name in ("CANONICAL_ONLY","TYPED_ONLY","EXACT"))
    share = q_a/(q_a+q_b)
    composed = (1.-share)*a-share*b if audit else a-share*(a+b)
    return composed, a-q_a, b-q_b, (a+b)-(q_a+q_b), echo-q_repeat


def measure(rows, fitted, audit, budget):
    models, query = fitted
    tapes = defaultdict(list)
    for r in sorted(rows,key=lambda r:(r["page"],r["source_line_start"],r["i"])):
        tapes[r["page"],r["role"]].append(r)
    categories = {panel:Counter() for panel in PANELS}
    scores = {panel:[] for panel in PANELS}
    census = Counter()
    proofs = []
    for (page_id,role), tape in sorted(tapes.items()):
        known,_,_ = models[role]
        for lag,a,b in ordered.pairs(tape,audit):
            census["available"] += 1
            if census["available"]%256==0:
                budget()
            anchor,target = a["word"],b["word"]
            if anchor not in known:
                census["unknown_anchor"] += 1
                continue
            if target not in known:
                census["unknown_target"] += 1
                continue
            has_a,has_b,neighbors=query(role,anchor)
            if neighbors is None:
                label = "no_classes" if not has_a and not has_b else ("canonical_only" if has_a else "typed_only")
                census[label] += 1
                continue
            a_only,b_only,shared,lanes=neighbors
            census["responsive"] += 1
            kind="CANONICAL_ONLY" if target in a_only else ("TYPED_ONLY" if target in b_only else
                 ("SHARED" if target in shared else ("EXACT" if target==anchor else "OTHER")))
            values=[score(kind,*mass,audit) for mass in lanes]
            panels=("NEAR",) if lag<=3 else ("LATER",)
            if lag<=3 and a["locus"]==b["locus"]:
                panels+=("SAME_LINE",)
            for panel in panels:
                categories[panel][kind]+=1
                scores[panel].append((values,lanes))
            proofs.append([page_id,role,lag,a["source_line_start"],a["i"],b["source_line_start"],b["i"],
                           kind,len(a_only),len(b_only),len(shared)])
    output={}
    for panel in PANELS:
        records=scores[panel]
        counts={c:categories[panel][c] for c in EVENTS}
        assert len(records)==sum(counts.values())
        sums={}
        for ri,ref in enumerate(REFERENCES):
            sums[ref]={k:fsum(values[ri][i] for values,_ in records) for i,k in enumerate(CONTRASTS)}
            for i,k in enumerate(("baseline_canonical","baseline_typed","baseline_repeat")):
                sums[ref][k]=fsum(lanes[ri][i] for _,lanes in records)
        output[panel]=dict(n=len(records),counts=counts,sums=sums)
    fields=("available","unknown_anchor","unknown_target","no_classes","canonical_only","typed_only","responsive")
    assert census["available"]==sum(census[k] for k in fields[1:])
    assert census["responsive"]==output["NEAR"]["n"]+output["LATER"]["n"]
    return dict(words=len(rows), census={k:census[k] for k in fields}, panels=output,
                fingerprints=sha256(encode(sorted(proofs))).hexdigest())


def assess(book,panel,seed,audit):
    cells={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n,groups = sum(x["n"] for x in cells.values()),len(cells)
    counts={k:sum(r["counts"][k] for r in cells.values()) for k in EVENTS}
    observed=counts["CANONICAL_ONLY"]+counts["TYPED_ONLY"]
    sites=sum(x["counts"]["CANONICAL_ONLY"]+x["counts"]["TYPED_ONLY"]>0 for x in cells.values())
    passed=all(a>=b for a,b in zip((n,groups,observed,sites),PANELS[panel],strict=True))
    tests={}
    for j,reference in enumerate(REFERENCES):
        tests[reference]={}
        for i,key in enumerate(CONTRASTS):
            values={g:x["sums"][reference][key]/x["n"] for g,x in cells.items()}
            tests[reference][key]=memory.infer(values,seed+10*j+i,audit,MARGIN) if passed else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=n,groups=groups,exclusive_events=observed,event_groups=sites,passes=passed),
                counts=counts,tests=tests)


def verdict(views):
    status=[x["panels"]["NEAR"]["tests"][ref]["COMPOSITION"]["status"]
            for x in views.values() for ref in REFERENCES]
    if "UNASSESSABLE" in status:
        return "UNASSESSABLE"
    if all(s=="POSITIVE" for s in status):
        return "CANONICAL_ONLY_RELATIVE_SHIFT"
    if all(s=="NEGATIVE" for s in status):
        return "TYPED_ONLY_RELATIVE_SHIFT"
    if all(s=="EQUIVALENT" for s in status):
        return "PRACTICAL_COMPOSITION_PARITY"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    projected=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,view in enumerate(VIEWS):
        rows=projected[view]
        assert len(rows)==(5000,12676)[vi]
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        fit_ids=sorted({r["fold"] for r in rows})
        assert len(fit_ids)==5
        book, fits={},{}
        for h in fit_ids:
            learn=[r for r in rows if r["fold"]!=h]
            train={r["group"] for r in learn}
            held={g for g in groups if folds[g]==h}
            assert train and held and not train&held and train|held==set(groups)
            model,evidence=fit(learn,audit,budget)
            fits[str(h)]=dict(train=sorted(train),held=sorted(held),train_slots=len(learn),fit=evidence)
            checkpoint(dict(stage="FIT_SEALED",view=view,fold=h))
            for g in sorted(held):
                book[g]=measure(groups[g],model,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=view,group=g,n=book[g]["census"]["responsive"]))
        assert set(book)==set(groups)
        views[view]=dict(panels={p:assess(book,p,2126000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                          ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from itertools import product
    known={"".join(seq):seq for length in range(1,5) for seq in product("ab",repeat=length)}
    p=neighbor_map(known,False)
    a=neighbor_map(known,True)
    for key in known:
        expected={k for k in known if local_stock.edit_distance(known[key],known[k])==1}
        assert p(key)==a(key)==expected
    forms=dict(ac=("A1","A3"),ab=("Z7",),aee=("A1","Z3"),abe=("Z7","A5"),ad=("A1","A4"))
    raw,group=(neighbor_map({w:tuple(w) for w in forms},False),neighbor_map(forms,True))
    assert "aee" in group("ac")-raw("ac") and "ab" in raw("ac")-group("ac") and "ad" in raw("ac")&group("ac")
    q=[Fraction(x,10) for x in (1,2,3,2,2)]
    for rate in [Fraction(0),Fraction(1,19),Fraction(7,10),Fraction(1)]:
        for family,sign in (({0,2},1),({1,2},-1),({3},0)):
            p0=sum(q[i] for i in family)
            marginal=[(1-rate)*mass+rate*mass/p0*int(j in family) for j,mass in enumerate(q)]
            assert sum(marginal)==1
            r = (1-q[0]/(q[0]+q[1]))*marginal[0] - q[0]/(q[0]+q[1])*marginal[1]
            assert (r>0)-(r<0)==sign*int(bool(rate))
            for kind in EVENTS:
                assert max(abs(x-y) for x,y in zip(score(kind,.1,.2,.2,False),score(kind,.1,.2,.2,True)))<1e-12


def owned_records():
    fixtures=(("ac",("A1","A3"),(1,1)),("ab",("Z7",),(2,)),("aee",("A1","Z3"),(1,2)),
              ("abe",("Z7","A5"),(2,1)),("ad",("A1","A4"),(1,1)),("ac",("A1","A3"),(1,1)),
              ("aee",("A1","Z3"),(1,2)))
    for row,split,folds in grouped.owned_records():
        tokens=list(row["tokens"][:1])
        units=list(row["units"][:1])
        spans=list(row["spans"][:1])
        offset=int(row["locus_id"].rsplit(".",1)[1])
        if offset % 4 < 2:
            yield row, split, folds
            continue
        for i in range(1,len(row["tokens"])):
            word,codes,widths=fixtures[(i+offset)%len(fixtures)]
            at=0
            segments=[]
            for code,n in zip(codes,widths,strict=True):
                segments.append(dict(start=at,end=at+n,code=code,rule_line=1))
                at+=n
            assert len(word)==at
            tokens.append(word)
            units.append(list(codes))
            spans.append(segments)
        yield row | dict(tokens=tokens,units=units,spans=spans),split,folds


def verify_producer_receipt(out, freeze, expected_path):
    fixed.verify_producer_receipt(out, freeze, expected_path)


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
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("NEAR","LATER"))
                   for v in result["views"].values())
        assert all(min(v["panels"]["NEAR"]["counts"][c] for c in ("CANONICAL_ONLY","TYPED_ONLY"))>0 for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["same-role lags and positive common off-fold role-known probabilities",
                     "independent operations and erasure-index neighbors in both alphabets",
                     "exact exclusive-class mixture signatures and full invented source paths"]))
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
