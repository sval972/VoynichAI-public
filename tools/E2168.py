"""Score held documented expansions using immediate unchanged neighbors."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2063 as historical, E2152 as previous

intervention, memory = previous.intervention, previous.memory
base, page, encode, SOURCE = previous.base, previous.page, previous.encode, previous.SOURCE
known = historical.known
OUT = "results/E2168"
REG = "data/metadata/E2168_registration.json"
PROTOCOL = "experiments/E2168_HELD_ABBREVIATION_CONTEXT_PROTOCOL.md"
CODE = "tools/E2168.py"
HARD_SECONDS = 240
MODELS = ("BASE", "SAME_CONTEXT", "TRANSFER_CONTEXT")
CONTRASTS = {"SAME_BASE": (1, 0), "TRANSFER_BASE": (2, 0), "TRANSFER_SAME": (2, 1)}
PANELS = {"ALL": (100, 18, 6), "NONMODAL": (30, 12, 4)}
MARGIN = F(1, 50)
EMPTY = Counter()


def original_line(items, audit):
    out = []
    for i, row in enumerate(items):
        if row is None:
            continue
        rid, pos, original_rank, raw, expanded, kind = row
        role = "LATER" if i else "FIRST"
        contexts = []
        for side in (-1, 1):
            j = i + side
            if not 0 <= j < len(items) or items[j] is None:
                continue
            _, _, target_rank, a, b, status = items[j]
            if target_rank != original_rank + side or status != "unchanged" or len(a) < 2:
                continue
            assert a == b
            geometry = side, role, "LATER" if j else "FIRST", len(a)
            if audit:
                facing = "".join(a[k] for k in (range(len(a) - 2, len(a)) if side < 0 else range(2)))
            else:
                facing = a[-2:] if side < 0 else a[:2]
            contexts.append((geometry, facing))
        out.append((rid, pos, raw, expanded, kind == "marked_changed", tuple(contexts)))
    return out


def intake(raw, audit, budget, checkpoint, owned):
    rows = defaultdict(lambda: defaultdict(list))
    digests = defaultdict(sha256)
    census, unassigned = Counter(), Counter()
    seen = set()
    last = -1
    for i, record in enumerate(raw.splitlines()):
        if i % 1024 == 0:
            checkpoint(dict(stage="SOURCE_ALIGNMENT", records=i))
        r = json.loads(record)
        rid, pos = r["record_id"], r["byte_start"]
        assert rid not in seen and pos > last
        seen.add(rid)
        last = pos
        p, line = r["page_event_path"], r["line_event_path"]
        status = r["status"]
        census[status] += 1
        if status == "excluded":
            assert r["reason"]
            result = None
        else:
            assert status == "accepted" and p and line
            a, b, kind = (r[k] for k in ("facs", "dipl", "class"))
            assert isinstance(a, str) and isinstance(b, str) and a and b
            if kind == "marked_changed":
                assert a != b and historical.calibration.spans_of(r, audit)
            else:
                assert kind in ("unchanged", "marked_unchanged") and a == b
            census[kind] += 1
            result = rid, pos, i, a, b, kind
        if p and line:
            rows[p][line].append(result)
            digests[p].update(record+b"\n")
        else:
            unassigned[status] += 1
    data = {}
    inventories = {}
    for p, lines in rows.items():
        source = [item for line in lines.values() for item in original_line(line, audit)]
        inventories[p] = dict(lines=len(lines), accepted=len(source), records=sum(map(len, lines.values())),
                              source_sha256=digests[p].hexdigest())
        if source:
            data[p] = source
        budget()
    assert sum(v["records"] for v in inventories.values()) + unassigned.total() == len(seen)
    assert sum(len(r) for r in data.values()) == census["accepted"]
    if not owned:
        assert dict(census) == known.hist.EXPECTED
        assert sum(p["lines"] for p in inventories.values()) == 3929 and len(data) == 123
    return data, inventories, dict(census), dict(unassigned)


def fit(data, pages, budget):
    forms = defaultdict(Counter)
    form_geometry = defaultdict(Counter)
    page_labels = defaultdict(set)
    global_features = defaultdict(Counter)
    geometry_features = defaultdict(Counter)
    label_features = defaultdict(Counter)
    exact_features = defaultdict(Counter)

    for p in pages:
        for _, _, written, label, marked, contexts in data[p]:
            if marked:
                forms[written][label] += 1
                page_labels[written, label].add(p)
                form_geometry[written, tuple(g for g, _ in contexts)][label] += 1
            for geometry, sign in contexts:
                global_features[geometry[0]][sign] += 1
                geometry_features[geometry][sign] += 1
                label_features[label, geometry][sign] += 1
                exact_features[written, label, geometry][sign] += 1
        budget()
    choices = {}
    for w, label_counts in forms.items():
        eligible = tuple(sorted(label for label in label_counts if len(page_labels[w, label]) >= 2))
        if len(eligible) >= 2:
            choices[w] = eligible
    proof = sha256(encode([(w,[(z, sorted(page_labels[w,z])) for z in choices[w]]) for w in sorted(choices)]))
    return (forms, form_geometry, choices, global_features, geometry_features,
            label_features, exact_features), dict(known_forms=len(forms),ambiguous_forms=len(choices),
                side_pair_support={str(k):len(v) for k,v in global_features.items()},candidate_inventory_sha256=proof.hexdigest())


def collapse(counts, labels):
    retained = tuple(counts[y] for y in labels)
    other = counts.total()-sum(retained)
    assert other >= 0
    return (*retained,other)


def normalize(values, audit):
    if audit:
        total = sum(values)
    else:
        total = fsum(values)
    return tuple(x / total for x in values)


def forecast(w, contexts, estimators, audit):
    forms, form_geometry, choices, side_features, geometry_features, label_features, exact_features = estimators
    labels = choices[w]
    statuses = tuple(g for g, _ in contexts)
    prior = collapse(forms[w],labels)
    local_prior = collapse(form_geometry.get((w,statuses), EMPTY), labels)
    half = F(1,2) if audit else .5
    generic = normalize(tuple(n+half for n in prior), audit)
    base = normalize(tuple(k+10*p for k,p in zip(local_prior,generic,strict=True)), audit)
    same, transfer = list(base), list(base)
    for geometry, observed in contexts:
        e = side_features.get(geometry[0],EMPTY)
        sign = observed if observed in e else None
        p_side = (e[sign]+half) / (e.total()+half*(len(e)+1))
        g = geometry_features.get(geometry,EMPTY)
        p_geometry = (g[sign]+20*p_side) / (g.total()+20)
        for i, label in enumerate(labels):
            entire = label_features.get((label,geometry),EMPTY)
            within = exact_features.get((w,label,geometry),EMPTY)
            other_n = entire.total()-within.total()
            other_k = entire[sign]-within[sign]
            assert 0 <= other_k <= other_n
            if audit:
                p_same = (within[sign]/p_geometry+20)/(within.total()+20)
                p_other = (other_k/p_geometry+20)/(other_n+20)
            else:
                p_same = ((within[sign]+20*p_geometry)/(within.total()+20))/p_geometry
                p_other = ((other_k+20*p_geometry)/(other_n+20))/p_geometry
            same[i] *= p_same
            transfer[i] *= p_other
    emissions = (base,normalize(same,audit),normalize(transfer,audit))
    assert all(abs(fsum(p)-1.) < 1e-11 and all(x>0 for x in p) for p in emissions)
    return labels, emissions


def score_page(rows, fitted, audit):
    by_panel = defaultdict(list)
    forms = defaultdict(set)
    counts = Counter()
    identities = sha256()
    for rid, pos, written, expansion, marked, contexts in rows:
        if not marked:
            continue
        counts["marked"] += 1
        if not contexts:
            counts["no_untreated_neighbor"] += 1
            continue
        if written not in fitted[2]:
            counts["ineligible_ambiguity"] += 1
            continue
        candidates, distributions = forecast(written,contexts,fitted,audit)
        known_target = expansion in candidates
        target = candidates.index(expansion) if known_target else len(candidates)
        scores = tuple(log2(p[target]) for p in distributions)
        correct = tuple(int(target == next(i for i, value in enumerate(q) if max(q)-value < 1e-12))
                        for q in distributions)
        base = distributions[0]
        nonmodal = known_target and max(base)-base[target] > 1e-12
        counts["selected"] += 1
        counts["outside"] += int(not known_target)
        counts["nonmodal"] += int(nonmodal)
        counts["two_sides"] += len(contexts)==2
        tag = sha256(written.encode("utf-8")).hexdigest()
        by_panel["ALL"].append((scores,correct))
        forms["ALL"].add(tag)
        if nonmodal:
            by_panel["NONMODAL"].append((scores,correct))
            forms["NONMODAL"].add(tag)
        identities.update(encode([rid,pos,tag,len(candidates),[g for g,_ in contexts],known_target,nonmodal]))
    summaries = {}
    for p in PANELS:
        lane = by_panel[p]
        summaries[p] = dict(n=len(lane),sum=[fsum(z[0][j] for z in lane) for j in range(len(MODELS))],
            top=[sum(z[1][j] for z in lane) for j in range(len(MODELS))],forms=sorted(forms[p]))
    assert counts["marked"] == counts["no_untreated_neighbor"]+counts["ineligible_ambiguity"]+counts["selected"]
    return dict(counts=dict(counts),panels=summaries,identity_sha256=identities.hexdigest())



def assess(book, inventory, name, seed, audit):
    rows = {k:v["panels"][name] for k,v in book.items() if v["panels"][name]["n"]}
    n = sum(v["n"] for v in rows.values())
    forms = set().union(*(v["forms"] for v in rows.values()))
    nonmodal = sum(v["counts"].get("nonmodal",0) for v in book.values())
    pages_with_nonmodal = sum(v["counts"].get("nonmodal",0)>0 for v in book.values())
    ready = all(x>=y for x,y in zip((n,len(rows),len(forms)),PANELS[name],strict=True))
    if name == "ALL":
        ready = ready and nonmodal>=20 and pages_with_nonmodal>=8
    scores = {}
    for j,(label,(a,b)) in enumerate(CONTRASTS.items()):
        values = {k:(r["sum"][a]-r["sum"][b])/r["n"] for k,r in rows.items()}
        scores[label] = memory.infer(values,seed+j,audit,MARGIN) if ready else dict(status="UNASSESSABLE")
    top = [sum(r["top"][j] for r in rows.values()) for j in range(len(MODELS))]
    return dict(support=dict(slots=n,pages=len(rows),forms=len(forms),nonmodal=nonmodal,
        pages_with_nonmodal=pages_with_nonmodal,passes=ready),
        top=top, tests=scores, recognized_pages=len(inventory))


def verdict(panels):
    card = panels["ALL"]
    if not card["support"]["passes"]:
        return "UNASSESSABLE_PRIMARY"
    status = {k:r["status"] for k,r in card["tests"].items()}
    same, transfer, residual = (status[n] for n in CONTRASTS)
    if transfer=="POSITIVE":
        if residual=="NEGATIVE":
            return "TRANSFER_GAIN_WITH_FORM_ADVANTAGE"
        return "BOTH_CONTEXT_ARMS_GAIN" if same=="POSITIVE" else "TRANSFER_CONTEXT_GAIN"
    if same=="POSITIVE":
        return "SAME_FORM_GAIN_TRANSFER_UNRESOLVED" if transfer!="NEGATIVE" else "SAME_FORM_GAIN_TRANSFER_LOSS"
    if same==transfer=="EQUIVALENT":
        return "PRACTICALLY_EQUIVALENT"
    return "OPEN_OR_MIXED"


def evaluate(raw, audit, budget, checkpoint, owned):
    data, inventory, counts, unassigned = intake(raw,audit,budget,checkpoint,owned)
    pages = sorted(data,key=lambda p:(sha256(encode(p)).hexdigest(),p))
    folds = [pages[i::5] for i in range(5)]
    assert all(folds)
    ledger, seals = {}, {}
    for fold, held in enumerate(folds):
        train = sorted(set(pages)-set(held))
        assert train and set(held).isdisjoint(train)
        values, proof = fit(data,train,budget)
        seals[str(fold)] = dict(held=sorted(held),train=train,train_rows=sum(len(data[p]) for p in train),fit=proof)
        checkpoint(dict(stage="FIT_SEALED",fold=fold,pages=len(train)))
        for p in sorted(held):
            ledger[p] = score_page(data[p],values,audit)
            checkpoint(dict(stage="PAGE_COMPLETE",page=p,selected=ledger[p]["counts"].get("selected",0)))
        del values
    assert set(ledger)==set(data)
    assert sum(v["counts"].get("marked",0) for v in ledger.values())==counts["marked_changed"]
    panels={name:assess(ledger,inventory,name,2168000+100*i,audit) for i,name in enumerate(PANELS)}
    return dict(outcome=verdict(panels),panels=panels,ledger=ledger,fits=seals,source_counts=counts,
                source_inventory=inventory,unassigned=unassigned,protected_access=False)


def qualify():
    rid=0
    tiny=[(rid,rid,0,"aaa","aaa","unchanged"),(1,1,1,"abc","abcd","marked_changed"),
          None,(3,3,4,"xyz","xyz","unchanged"),(4,4,5,"eee","eee","unchanged")]
    assert original_line(tiny,False)==original_line(tiny,True)
    assert len(original_line(tiny,False)[1][-1])==1
    assert len(original_line([tiny[0],tiny[3]],False)[0][-1])==0
    geometry = (-1,"LATER","FIRST",3)
    rows={}
    for p in ("a","b","c"):
        rows[p]=[
            (1,1,"amb","yes",True,((geometry,"xx"),)),
            (2,2,"amb","no",True,((geometry,"zz"),)),
            (3,3,"variant","yes",False,((geometry,"xx"),)),
            (4,4,"variant","no",False,((geometry,"zz"),)),
            (5,5,"amb","rare",True,((geometry,"qq"),))] if p=="c" else [
            (1,1,"amb","yes",True,((geometry,"xx"),)),
            (2,2,"amb","no",True,((geometry,"zz"),)),
            (3,3,"variant","yes",False,((geometry,"xx"),)),
            (4,4,"variant","no",False,((geometry,"zz"),))]
    estimation,_=fit(rows,sorted(rows),lambda:None)
    candidates,actual=forecast("amb",((geometry,"xx"),),estimation,False)
    assert candidates==("no","yes")
    rational=forecast("amb",((geometry,"xx"),),estimation,True)[1]
    for a,q in zip(actual,rational,strict=True):
        assert all(abs(x-y)<1e-13 for x,y in zip(a,q,strict=True))
    assert actual[1][1]>actual[0][1] and actual[2][1]>actual[0][1]
    flipped=forecast("amb",((geometry,"zz"),),estimation,True)[1]
    assert flipped[1][1]<flipped[0][1] and flipped[2][1]<flipped[0][1]
    unseen=forecast("amb",((geometry,"unseen"),),estimation,True)[1]
    assert all(x[-1]>0 for x in unseen)


def fixture():
    i=0
    for p in range(123):
        title=f"owned-{p:03d}"
        for j in range(32):
            line=f"line-{j:02d}"
            for k in range(5):
                form=(j*5+k)%8
                written_mark="b" if (p//4+j//4+k)%2 else "d"
                minority=(j+k+p)%4==3
                label="mn" if minority else "st"
                if p==0 and j==0 and k==0:
                    label="rz"
                ctx="satu" if minority else "fara"
                yield intervention.previous.plain(title,line,i,ctx)
                i+=1
                literal=("a"+chr(97+form), "c")
                yield known.prior.example(title,line,i,list(literal),[(written_mark,label)])
                i+=1
                yield intervention.previous.plain(title,line,i,ctx)
                i+=1
            if j==0:
                excluded=intervention.previous.plain(title,line,i,"held")
                yield excluded | dict(status="excluded",reason="owned barrier")
                i+=1


def verify_producer_receipt(out,freeze,expected):
    receipt=base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"]==freeze and receipt["status"]=="COMPLETE"
    assert receipt["sources_consumed"]==[expected]
    payload=f"{out}/producer.json.gz"
    assert receipt["outputs"]=={payload:base.sha(payload)}
    assert not (ROOT/out/"producer_original_failure.json").exists()


def run_once(path, digest, out, audit, freeze, owned=False):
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
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E013_PAIRED_ONLY"))
            consumed.append(path)
            raw = intervention.previous.archive.read(path,digest)
            result = evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise




def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        path=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/path,"xb") as f:
            for r in fixture():
                f.write(encode(r))
        digest=base.sha(path)
        run_once(path,digest,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,digest,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        a=base.readgz(out+"/producer.json.gz")
        assert a["source_counts"]["accepted"]==59040 and a["source_counts"]["excluded"]==123
        assert len(a["ledger"])==123 and a["panels"]["ALL"]["support"]["passes"]
        assert a["panels"]["NONMODAL"]["support"]["passes"]
        assert a["panels"]["ALL"]["tests"]["TRANSFER_BASE"]["status"]=="POSITIVE"
        assert a["panels"]["ALL"]["tests"]["SAME_BASE"]["status"]=="POSITIVE"
        assert sum(v["counts"].get("outside",0) for v in a["ledger"].values())==1
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["finite existing, opposite and unknown label controls",
            "same-form and cross-form context forecasts on fully separate invented page folds",
            "full paired invented archive with barriers, frozen target admission and separate unknown outcome"]))
    print(out+"/qualification.json")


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
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
