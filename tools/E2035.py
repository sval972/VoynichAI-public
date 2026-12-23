"""Compare distinct donor edit laws on complete familiar word forecasts."""
from collections import Counter, defaultdict
from fractions import Fraction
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
from tools import E2031 as replacement

spans, bridge, base, page, encode = (replacement.spans, replacement.bridge, replacement.base,
                                   replacement.page, replacement.encode)
ref, markers, roles = replacement.ref, replacement.markers, replacement.roles
SOURCE, VIEWS, MAPS, Q = replacement.SOURCE, replacement.VIEWS, replacement.MAPS, replacement.Q
AREA = Q * Q
OUT = "results/E2035"
REG = "data/metadata/E2035_registration.json"
PROTOCOL = "experiments/E2035_MATCHED_DONOR_FORECAST_PROTOCOL.md"
CODE = "tools/E2035.py"
HARD_SECONDS = 840
MODELS = ("BASE","REPLACE","INSERT")
EVENTS = ("EXACT","SUBSTITUTE","INDEL","REPLACE_ONLY")
SAMPLES = ("FULL","DONOR_ABSENT")
STRENGTH = 20
ANCHORS = (((30633,30,99,3725,699,14.753694016),
            (30633,30,99,3725,1043,16.914896360)),
           ((220169,42,150,11085,4712,15.518906208),
            (220169,42,150,11085,6694,22.590856764)))


def width_buckets(words, widths):
    buckets = defaultdict(list)
    for w in words:
        buckets[widths[w]].append(w)
    return buckets


def match_neighbors(graph, widths, audit):
    if audit:
        links = []
        for edge_set in (graph.edges[-1], graph.edges[1]):
            book = defaultdict(list)
            for a,b in edge_set:
                book[a].append(b)
                book[b].append(a)
            links.append(book)
    else:
        links = graph.neighbors[-1],graph.neighbors[1]
    table = defaultdict(dict)
    for word in sorted(links[0].keys() & links[1].keys()):
        a,b = (width_buckets(g[word],widths) for g in links)
        for k in a.keys() & b.keys():
            table[k][word] = (sorted(a[k]), sorted(b[k]))
    return table


def pack_bucket(expected, total, audit):
    if audit:
        numbers = {w:divmod(x.numerator,x.denominator) for w,x in expected.items()}
        whole = {w:int(y[0]) for w,y in numbers.items()}
        excess = {w:Fraction(y[1],expected[w].denominator) for w,y in numbers.items()}
    else:
        whole = {w:x.numerator//x.denominator for w,x in expected.items()}
        excess = {w:x-whole[w] for w,x in expected.items()}
    missing = total-sum(whole.values())
    assert 0<=missing<=len(whole)
    for w in sorted(whole,key=lambda w:(-excess[w],w))[:missing]:
        whole[w] += 1
    assert sum(whole.values())==total and min(whole.values())>0
    return whole


def transport_bucket(q, words, links, counts, side, size, total, audit):
    denom = {u:sum(q[x] for x in near[side]) for u,near in links.items()}
    if audit:
        inverse = defaultdict(list)
        for u,near in links.items():
            for w in near[side]:
                inverse[w].append(u)
        concentration = {w:sum((Fraction(counts[u],denom[u]) for u in us),Fraction()) for w,us in inverse.items()}
    else:
        concentration = defaultdict(Fraction)
        for u,near in links.items():
            contribution = Fraction(counts[u],denom[u])
            for w in near[side]:
                concentration[w] += contribution
    assert sum(q[w]*v for w,v in concentration.items())==size
    expected = {w:q[w]*(STRENGTH+total*concentration.get(w,0))/Fraction(STRENGTH+size)
                for w in words}
    assert sum(expected.values())==total
    return pack_bucket(expected,total,audit),set(concentration)


def laws(q, d, buckets, matched, audit):
    forecasts = {m:q.copy() for m in MODELS[1:]}
    hits = [set(),set()]
    active = {}
    for k, by_word in matched.items():
        pool = {u:near for u,near in by_word.items() if d[u]}
        if not pool:
            continue
        words = buckets[k]
        total = sum(q[w] for w in words)
        size = sum(d[u] for u in pool)
        active[k] = size
        for i, m in enumerate(MODELS[1:]):
            converted, cover = transport_bucket(q,words,pool,d,i,size,total,audit)
            forecasts[m].update(converted)
            hits[i].update(cover)
    assert all(p.keys()==q.keys() and sum(p.values())==Q for p in forecasts.values())
    return dict(BASE=q,**forecasts),hits,active


def score_part(target, donors, fit, graphs, full_width, buckets, cohorts, audit, budget):
    if not target:
        return dict(scores={},products={},roles=[],parts=0,words=0,pairs=0)
    roster = sorted({r.cell[1] for r in target})
    prob = ref.local_profiles(donors,fit,roster,audit)
    packed = {r:bridge.bound.fitpack.integer_law(p,audit) for r,p in prob.items()}
    assert all(min(p.values())>0 for p in packed.values())
    donor_roles = defaultdict(Counter)
    for x in donors:
        donor_roles[x.cell[1]][x.word] += 1
    donor_all = sum(donor_roles.values(), Counter())
    other = {r:donor_all-donor_roles[r] for r in roster}
    out = dict(scores={},products={},roles=roster,parts=1,words=len(target),pairs=0,marginal_sha=
        sha256(encode([(r,sorted(q.items())) for r,q in sorted(packed.items())])).hexdigest())
    for m,graph in graphs.items():
        by_role = {r:laws(q,other[r],buckets,cohorts[m],audit) for r,q in packed.items()}
        obs = spans.cross_counts(target,graph,audit)
        n = sum(row[0] for row in obs.values())
        if m==MAPS[0]:
            out["pairs"] = n
        assert n == out["pairs"]
        out["scores"][m] = []
        out["products"][m] = []
        for x in target:
            w,r = x.word,x.cell[1]
            forecasts,hits,active = by_role[r]
            out["scores"][m].append([*(forecasts[k][w] for k in MODELS),
                int(full_width[w] in active),int(w not in donor_all),*(int(w in s) for s in hits)])
        for (a,b),(pairs,*count) in obs.items():
            predicted = {k:bridge.reference.event_masses(by_role[a][0][k],by_role[b][0][k],graph,audit)
                         for k in MODELS}
            out["products"][m].append(dict(roles=[a,b],pairs=pairs,count=count,expected=predicted))
        budget()
    return out


def support(summary):
    rows = list(summary.values())
    s = {k:sum(r[k] for r in rows) for k in ("slots","active","replace_hits","insert_hits")}
    s.update(groups=len(rows),active_groups=sum(r["active"]>0 for r in rows),
             replace_groups=sum(r["replace_hits"]>0 for r in rows),insert_groups=sum(r["insert_hits"]>0 for r in rows))
    return s


def vote(effects, form):
    challenger = "INSERT" if form=="REPLACE" else "REPLACE"
    return effects[f"{form}_BASE"]["positive"] and effects[form+"_"+challenger]["positive"]


def scores(parts_by_group, m, seed, audit):
    assessments = {}
    for si,sample in enumerate(SAMPLES):
        numeric = {}
        for g,parts in parts_by_group.items():
            selected = [v for p in parts for v in p["scores"].get(m,()) if si==0 or v[4]]
            if not selected:
                continue
            summary = dict(slots=len(selected),active=sum(v[3] for v in selected),
                           replace_hits=sum(v[5] for v in selected),insert_hits=sum(v[6] for v in selected))
            one = fsum(log2(v[1]/v[0]) for v in selected)
            two = fsum(log2(v[2]/v[0]) for v in selected)
            numeric[g] = summary | dict(gain=[one,two])
        gate = support(numeric)
        a,k,h,t = (1000,25,50,15) if si==0 else (200,20,20,10)
        gate["passes"] = (gate["active"]>=a and gate["active_groups"]>=k and
                           min(gate["replace_hits"],gate["insert_hits"])>=h and
                           min(gate["replace_groups"],gate["insert_groups"])>=t)
        ret = assessments[sample] = dict(group_sums=numeric,support=gate,status="UNASSESSABLE")
        if not gate["passes"]:
            continue
        names = ("REPLACE_BASE","INSERT_BASE","REPLACE_INSERT","INSERT_REPLACE")
        def values(row):
            a,b = (s/row["slots"] for s in row["gain"])
            return a,b,a-b,b-a
        effect = {name:roles.inference.interval({g:values(x)[i] for g,x in numeric.items()},
                  seed+10*si+i,audit,0.01 if si==0 else 0.005) for i,name in enumerate(names)}
        winner = next((x for x in MODELS[1:] if vote(effect,x)),"OPEN")
        ret.update(effects=effect,status=winner)
    return assessments


def recurrence(parts_by_group, m, seed, audit):
    groups = {}
    for g,parts in parts_by_group.items():
        valid = [p for p in parts if p["pairs"]]
        cells = [row for p in valid for row in p["products"][m]]
        n = sum(row["pairs"] for row in cells)
        if not n:
            continue
        groups[g] = dict(pairs=n, parts=len(valid), words=sum(p["words"] for p in valid),
            counts=[sum(row["count"][i] for row in cells) for i in range(len(EVENTS))],
            expected={k:[sum(row["pairs"]*row["expected"][k][i] for row in cells)
                         for i in range(len(EVENTS))] for k in MODELS})
    gate = replacement.support([r for r in groups.values()])
    ret = dict(groups=groups,support=gate,calibrated=[])
    if gate["passes"]:
        results = {}
        for j,k in enumerate(MODELS):
            panels = {}
            for i,event in enumerate(EVENTS):
                data = {g:[Fraction(1000*(r["counts"][i]*AREA-r["expected"][k][i]),r["pairs"]*AREA)]*2
                        for g,r in groups.items()}
                panels[event] = roles.statistic(data,seed+5*j+i,audit,1)
            results[k] = panels
        ret.update(effects=results,calibrated=[k for k,es in results.items() if all(x["equivalent"] for x in es.values())])
    return ret


def decision(panels):
    if any(s["status"]=="UNASSESSABLE" for p in panels for s in p["score"].values()):
        return "UNASSESSABLE"
    for k in MODELS[1:]:
        if all(s["status"]==k for p in panels for s in p["score"].values()):
            if all(k in p["recurrence"]["calibrated"] for p in panels):
                return k+"_JOINT"
            return k+"_SCORE_ONLY"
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
        widths = {w:(len(w),len(c)) for w,c in canonical.items()}
        alphabet = {c:chr(0xe000+i) for i,c in enumerate(sorted({a for w in canonical.values() for a in w}))}
        ledger, fits = {},{}
        for f in sorted({folds[g] for g in pages}):
            fit = ref.hidden.WidthFit([x for g,b in pages.items() if folds[g]!=f
                                      for rows in b.values() for x in rows])
            words = sorted(fit.familiar)
            original, fig = bridge.graph_pair(words,canonical,alphabet,audit)
            graphs = {m:spans.new_graph(original[m],words,units,audit,budget)
                      for m,units in zip(MAPS,(typed,canonical),strict=True)}
            buckets = width_buckets(words,widths)
            cohorts = {m:match_neighbors(graph,widths,audit) for m,graph in graphs.items()}
            fits[str(f)] = fig | dict(matches={m:sum(len(d) for d in c.values()) for m,c in cohorts.items()})
            checkpoint(dict(view=v,stage="HELD_FOLD_MODELS",fold=f,types=len(words)))
            for group,book in sorted(pages.items()):
                if folds[group]!=f:
                    continue
                out = ledger[group] = {}
                for p,rows in book.items():
                    frame = ref.parity.divide(rows,audit)
                    sides = [replacement.admit(x,fit,False) for x in frame] if frame else []
                    parts = [score_part(x,sides[1-i],fit,graphs,widths,buckets,cohorts,audit,budget)
                             for i,x in enumerate(sides)]
                    out[p] = dict(original_slots=len(rows),parts=parts)
                checkpoint(dict(view=v,stage="GROUP_COMPLETE",group=group,fold=f,pages=len(book)))
        by_group = {g:[p for d in book.values() for p in d["parts"]] for g,book in ledger.items()}
        panels = {}
        for mi,m in enumerate(MAPS):
            seed = 2035000+100*vi+50*mi
            r = recurrence(by_group,m,seed+25,audit)
            panels[m] = dict(recurrence=r,score=scores(by_group,m,seed,audit))
            if not owned:
                s = r["support"]
                anchor = ANCHORS[vi][mi]
                assert tuple(s[k] for k in ("pairs","groups","parts","words","events"))==anchor[:5]
                assert abs(r["effects"]["BASE"]["REPLACE_ONLY"]["mean"]-anchor[5])<1e-8
        views[v] = dict(ledger=ledger,panels=panels,fits=fits)
    verdict = decision([p for v in views.values() for p in v["panels"].values()])
    return dict(outcome=verdict,views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    words = ["aby","ay","cby","zz","zzz"]
    widths = {w:(len(w),len(w)) for w in words}
    buckets = width_buckets(words,widths)
    graph = bridge.graph_from(((),[("aby","ay"),("zz","zzz")],[("ay","cby")]))
    q = {w:Q//len(words) for w in words}
    exact = None
    for audit in (False,True):
        edges = match_neighbors(graph,widths,audit)
        assert edges == {(3,3):{"ay":(["cby"],["aby"])}}
        p,hits,active = laws(q,Counter({"ay":20,"zz":20}),buckets,edges,audit)
        assert active == {(3,3):20} and hits == [{"cby"},{"aby"}]
        assert (p["REPLACE"]["cby"],p["INSERT"]["cby"]) == (4*Q//10,Q//10)
        assert (p["INSERT"]["aby"],p["REPLACE"]["aby"]) == (4*Q//10,Q//10)
        assert p["REPLACE"]["zzz"] == p["INSERT"]["zzz"] == Q//10
        assert all(sum(p[k][w] for w in buckets[b])==sum(q[w] for w in buckets[b]) for k in MODELS for b in buckets)
        no,zero,scope = laws(q,Counter({"zz":1}),buckets,edges,audit)
        assert set(zero[0])==set(zero[1])==set() and not scope and all(v==q for v in no.values())
        different = widths | {"cby":(3,2)}
        assert not match_neighbors(graph,different,audit)
        if exact is not None:
            assert exact==p
        exact=p
        empty = scores({},"TYPED",2035000,audit)
        assert all(s["status"]=="UNASSESSABLE" for s in empty.values())
        for mode,target in (("REPLACE","cby"),("INSERT","aby"),("OPEN","zzz")):
            favored = [p[k][target] for k in MODELS]
            graded = favored+[1,1,0,0]
            neutral = [q[target]]*3+[1,1,1,1]
            data = {f"g{g:02d}":[dict(scores={"TYPED":[graded]*45+[neutral]*5})] for g in range(25)}
            assert all(s["status"]==mode for s in scores(data,"TYPED",2035000,audit).values())


def fixture():
    from tools import E2013 as prior

    for row, split, folds in prior.fixture():
        number = int(row["locus_id"].rsplit(".",1)[1])
        flip = row["locus_id"].split(".",1)[0].endswith("r")
        variant = "cby" if (number%2)==flip else "aby"
        words, units, positions = (row[k].copy() for k in ("tokens","units","spans"))
        for i,w in ((0,"ay"),(1,variant),(2,variant),(4,variant),(6,"ay")):
            words[i] = w
            units[i] = ["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in w]
            positions[i] = [dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
        yield row | dict(tokens=words,units=units,spans=positions),split,folds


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
            for r,split,folds in fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(x["support"]["passes"] for v in result["views"].values() for m in v["panels"].values()
                   for x in m["score"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact matched donor kernel and width conservation","replacement, insertion and unsupported-decoy scoring",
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
