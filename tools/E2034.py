"""Separate observed role inventories from placement of replacement-only relatives."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2031 as replacement

spans, bridge, base, page, encode = (replacement.spans, replacement.bridge, replacement.base,
                                   replacement.page, replacement.encode)
ref, markers, roles = replacement.ref, replacement.markers, replacement.roles
SOURCE, VIEWS, MAPS = replacement.SOURCE, replacement.VIEWS, replacement.MAPS
OUT = "results/E2034"
REG = "data/metadata/E2034_registration.json"
PROTOCOL = "experiments/E2034_REPLACEMENT_INVENTORY_PROTOCOL.md"
CODE = "tools/E2034.py"
HARD_SECONDS = 360
SCOPES = ("ROLE", "ROLE_WIDTH")
ANCHORS = (((30633,30,99,3725,699,30.47), (30633,30,99,3725,1043,40.78)),
           ((220169,42,150,11085,4712,31.41), (220169,42,150,11085,6694,46.60)))


def cells(target, widths, stratify):
    book = defaultdict(lambda: defaultdict(Counter))
    for r in target:
        role = r.cell[1]
        key = (role, *widths[r.word]) if stratify else (role,)
        book[key][r.line][r.word] += 1
    return book


def event_mass(a, b, edges, audit):
    if audit:
        return sum(n*m for w,n in a.items() for v,m in b.items() if v in edges.get(w, ()))
    return sum(n*sum(b[y] for y in edges.get(w, ())) for w,n in a.items())


def tabulate(book, graph, audit):
    edges = graph.neighbors[-1] if not audit else {w: set(ys) for w,ys in graph.neighbors[-1].items()}
    inventory = {key: sum(lines.values(), Counter()) for key,lines in book.items()}
    out = []
    for a in sorted(book):
        for b in sorted(book):
            if a[0] >= b[0]:
                continue
            left, right = book[a], book[b]
            total = inventory[a].total()*inventory[b].total()
            if audit:
                opportunities = [0,0]
                events = [0,0]
                for (p, la), (q, lb) in product(left.items(), right.items()):
                    placement = int(p == q)
                    opportunities[placement] += la.total()*lb.total()
                    events[placement] += event_mass(la, lb, edges, audit)
                assert sum(opportunities) == total
            else:
                inside = sum(left[p].total()*right[p].total() for p in left.keys() & right.keys())
                hit_inside = sum(event_mass(left[p], right[p], edges, audit) for p in left.keys() & right.keys())
                hit_total = event_mass(inventory[a], inventory[b], edges, audit)
                opportunities = [total-inside, inside]
                events = [hit_total-hit_inside, hit_inside]
            assert all(0 <= hit <= n for hit,n in zip(events, opportunities, strict=True))
            out.append([a,b,*opportunities,*events])
    return out


def totals(rows):
    slots, hits, mobile = [0,0], [0,0], [0,0]
    expected = [Fraction(),Fraction()]
    for _,_,n,s,c,d in rows:
        mass = Fraction(c+d,n+s)
        for i,(length,event) in enumerate(((n,c),(s,d))):
            slots[i] += length
            hits[i] += event
            expected[i] += length*mass
            mobile[i] += length if 0 < mass < 1 else 0
    assert sum(expected) == sum(hits)
    return dict(n=slots, events=hits, ref=list(map(str,expected)), mobile=mobile)


def assess(ledger, m, seed, audit):
    groups = {}
    for group, pages in ledger.items():
        parts = [p for data in pages.values() for p in data["parts"] if p["pairs"]]
        if not parts:
            continue
        rows = {k: totals(row for p in parts for row in p["maps"][m][k]) for k in SCOPES}
        assert rows["ROLE"]["n"] == rows["ROLE_WIDTH"]["n"]
        assert rows["ROLE"]["events"] == rows["ROLE_WIDTH"]["events"]
        groups[group] = dict(parts=len(parts), words=sum(p["words"] for p in parts), **rows)
    width = [g["ROLE_WIDTH"] for g in groups.values()]
    support = dict(groups=len(width), pairs=sum(w["n"][0] for w in width),
                   same_line=sum(w["n"][1] for w in width), events=sum(w["events"][0] for w in width),
                   event_groups=sum(w["events"][0]>0 for w in width),
                   mobile=sum(w["mobile"][0] for w in width),
                   mobile_groups=sum(w["mobile"][0]>0 for w in width),
                   parts=sum(g["parts"] for g in groups.values()), words=sum(g["words"] for g in groups.values()))
    support["passes"] = (support["pairs"]>=5000 and support["groups"]>=25 and support["events"]>=50
                         and support["event_groups"]>=15 and support["mobile"]>=1000 and support["mobile_groups"]>=20)
    evidence = dict(groups=groups,support=support,decision="UNASSESSABLE")
    if not groups:
        return evidence
    components = {x:{} for x in ("ROLE","ROLE_WIDTH","WIDTH_MINUS_ROLE")}
    observed, role_inventory, width_inventory = [], [], []
    for g,data in groups.items():
        a,b = (data[k] for k in SCOPES)
        inside, across = b["n"][1], b["n"][0]
        factor = Fraction(1000,across)
        obs = factor*b["events"][0]
        role_rate, width_rate = (factor*Fraction(row["ref"][0]) for row in (a,b))
        observed.append(obs)
        role_inventory.append(role_rate)
        width_inventory.append(width_rate)
        components["ROLE"][g] = obs-role_rate
        components["ROLE_WIDTH"][g] = obs-width_rate
        components["WIDTH_MINUS_ROLE"][g] = width_rate-role_rate
        assert components["ROLE"][g] == components["ROLE_WIDTH"][g]+components["WIDTH_MINUS_ROLE"][g]
        deficit = b["events"][1]-Fraction(b["ref"][1])
        assert deficit == -(b["events"][0]-Fraction(b["ref"][0]))
        assert inside or deficit==0
    evidence["points"] = {k:float(sum(series)/len(series))
                           for k,series in zip(("observed",*SCOPES),(observed,role_inventory,width_inventory),strict=True)}
    if support["passes"]:
        all_effects = {k:roles.statistic({g:[u,u] for g,u in values.items()}, seed+i, audit,1)
                       for i,(k,values) in enumerate(components.items())}
        evidence.update(effects=all_effects,decision=replacement.decision(all_effects["ROLE_WIDTH"]))
    return evidence


def outcome(statuses):
    if "UNASSESSABLE" in statuses:
        return "UNASSESSABLE"
    for rule, status in (("EQUIVALENT","INVENTORY_SUFFICIENT_FOR_RATE"),
                         ("POSITIVE","EXCESS_BETWEEN_LINES"), ("NEGATIVE","EXCESS_WITHIN_LINES")):
        if all(x == rule for x in statuses):
            return status
    return "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for vi,v in enumerate(VIEWS):
        canonical,inverse = {},{}
        pages = defaultdict(lambda: defaultdict(list))
        for locus,row in sorted(entries[v].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        typed = {w:tuple(w) for w in canonical}
        widths = {w:(len(w),len(form)) for w,form in canonical.items()}
        alphabet = {c:chr(0xe000+i) for i,c in enumerate(sorted({a for w in canonical.values() for a in w}))}
        ledger, fits = {},{}
        for f in sorted({folds[g] for g in pages}):
            fit = ref.hidden.WidthFit([x for g,b in pages.items() if folds[g] != f
                                      for rows in b.values() for x in rows])
            words = sorted(fit.familiar)
            original, figure = bridge.graph_pair(words,canonical,alphabet,audit)
            graphs = {m:spans.new_graph(original[m],words,units,audit,budget)
                      for m,units in zip(MAPS,(typed,canonical),strict=True)}
            fits[str(f)] = figure | dict(G_edges={m:len(graphs[m].edges[-1]) for m in MAPS})
            checkpoint(dict(view=v, stage="FROZEN_FOLD_GRAPHS", fold=f, types=len(words)))
            for g,data in sorted(pages.items()):
                if folds[g] != f:
                    continue
                result = ledger[g] = {}
                for p, rows in data.items():
                    parts = []
                    for side in (ref.parity.divide(rows,audit) or ()):
                        eligible = replacement.admit(side,fit,False)
                        frames = {k:cells(eligible,widths,k=="ROLE_WIDTH") for k in SCOPES}
                        maps = {m:{k:tabulate(frame,graph,audit) for k,frame in frames.items()}
                                for m,graph in graphs.items()}
                        options = {sum(row[2] for row in maps[m][s]) for m in MAPS for s in SCOPES}
                        assert len(options)==1
                        parts.append(dict(words=len(eligible),pairs=options.pop(),maps=maps,
                           roster_sha=sha256(encode([(r.line,r.index,r.cell[1]) for r in eligible])).hexdigest()))
                        budget()
                    result[p] = dict(original_slots=len(rows), parts=parts)
                checkpoint(dict(view=v,stage="GROUP_COMPLETE",group=g,fold=f,pages=len(data)))
        panels = {m:assess(ledger,m,2034000+100*vi+10*i,audit) for i,m in enumerate(MAPS)}
        if not owned:
            for i,m in enumerate(MAPS):
                p = panels[m]
                s = p["support"]
                actual = tuple(s[k] for k in ("pairs","groups","parts","words","events"))
                assert actual == ANCHORS[vi][i][:5]
                assert abs(p["points"]["observed"]-ANCHORS[vi][i][5])<0.0051
        views[v] = dict(ledger=ledger,panels=panels,fits=fits,
                        mapping_sha=sha256(encode(sorted(canonical.items()))).hexdigest())
    statuses = [p["decision"] for v in views.values() for p in v["panels"].values()]
    return dict(outcome=outcome(statuses),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from itertools import permutations

    first = ("ay", "ay", "bw")
    body = ("cby", "cby", "wvx")
    final = ("zzzz",)*3
    vocabulary = sorted(set(first+body+final))
    edges = {"ay":{"cby"}, "cby":{"ay"}}
    widths = {w:(len(w),len(w)) for w in vocabulary}
    graph = bridge.graph_from(((),(),[("ay","cby")]))
    oracle = [0,0]
    draws = 0
    for a,b in product(permutations(first),permutations(body)):
        for i,x in enumerate(a):
            for j,y in enumerate(b):
                oracle[int(i==j)] += int(y in edges.get(x,()))
        draws += 1
    assert [Fraction(x,draws) for x in oracle] == [Fraction(8,3),Fraction(4,3)]
    for audit in (False,True):
        for arranged, observed in ((body,[2,2]), (("cby","wvx","cby"),[3,1])):
            target = [r for i,line in enumerate(zip(first,arranged,final,strict=True))
                      for r in ref.half.span(f"toy.{i+1}",line)]
            for stratified in (False,True):
                raw = tabulate(cells(target,widths,stratified),graph,audit)
                q = totals(raw)
                assert q["n"] == [18,9] and q["events"] == observed
                assert list(map(Fraction,q["ref"])) == [Fraction(8,3),Fraction(4,3)]
                assert q["mobile"] == [6,3]
            constrained = widths | {"wvx":(3,2)}
            q = totals(tabulate(cells(target,constrained,True),graph,audit))
            assert q["n"] == [18,9] and q["events"] == observed
            assert list(map(Fraction,q["ref"])) == [Fraction(8,3),Fraction(4,3)]
            assert q["mobile"] == [4,2]
        assert assess({},"TYPED",2034000,audit)["decision"] == "UNASSESSABLE"
    assert outcome(["POSITIVE"]*4) == "EXCESS_BETWEEN_LINES"
    assert outcome(["NEGATIVE"]*4) == "EXCESS_WITHIN_LINES"
    assert outcome(["EQUIVALENT"]*4) == "INVENTORY_SUFFICIENT_FOR_RATE"
    assert outcome(["EQUIVALENT","OPEN"]*2) == "OPEN"
    assert outcome(["UNASSESSABLE","OPEN"]*2) == "UNASSESSABLE"


def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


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
                path=path, sha256=digest, role="DERIVED_E008_TRAIN_ONLY"))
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
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in spans.fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(m["support"]["passes"] for v in result["views"].values() for m in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact permutation oracle with duplicate occurrences","signed allocation and mobility",
                                "real producer receipt and decision branches","both full invented phases"]))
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
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
