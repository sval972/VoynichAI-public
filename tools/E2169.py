"""Select an earlier spelling using the immediately preceding observed shape."""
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

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2163 as previous, E2160 as joint
from tools.E2169_donors import Donor, choose, conditional_probability, qualify_donors, shape

SOURCE,VIEWS,HARD_SECONDS=previous.SOURCE,previous.VIEWS,previous.HARD_SECONDS
base,page,encode,markers=previous.base,previous.page,previous.encode,previous.markers
grouped,memory=previous.grouped,previous.memory
OUT="results/E2169"
REG="data/metadata/E2169_registration.json"
PROTOCOL="experiments/E2169_CAUSAL_CUE_RECALL_PROTOCOL.md"
CODE="tools/E2169.py"
MODELS=("INDEX","RECENT","CUE","AGE")
CONTRASTS={"CUE_INDEX":(2,0),"CUE_RECENT":(2,1),"CUE_AGE":(2,3)}
PANELS={"FULL":(1000,20),"UNFAMILIAR":(150,15),"DIVERGENT":(200,18)}
EVENTS={
    "CUE_TOKEN":(200,18,F(1,50)),
    "RECENT_TOKEN":(200,18,F(1,50)),
    "AGE_TOKEN":(200,18,F(1,50)),
    "ANY_DONOR":(200,18,F(1,50)),
}


def group_record(rows,q,stock,fit,audit,budget):
    t,r=fit["t"],fit["r"]
    history=defaultdict(list)
    latest={}
    pools=defaultdict(list)
    written={}
    scores,events=defaultdict(list),defaultdict(list)
    counts=Counter()
    proof=sha256()
    for i,row in enumerate(rows):
        w,role=row["word"],row["role"]
        page_id,line,slot=row["page"],row["source_line_start"],row["i"]
        source=(page_id,row["locus"])
        stream=page_id,role
        role_history=history[stream]
        ordinal=len(role_history)
        earlier=written.get((*source,slot-1))
        s=shape(w)
        if audit:
            old=next((x for x in reversed(role_history) if shape(x)==s),None)
        else:
            old=latest.get((stream,s))
        choices=(old,)*len(MODELS)
        active=False
        age_matched=False
        if earlier is not None:
            cue, previous_role=earlier
            eligible=pools[stream,previous_role,s]
            nearest, matched, peer, age_matched=choose(eligible,line,ordinal,cue,audit)
            if nearest is not None:
                choices=(old,nearest.word,matched.word,peer.word)
                counts["has_earlier_line_donor"]+=1
                if matched.rank!=nearest.rank:
                    counts["cue_older_than_recency"]+=1
                active=age_matched and matched.word not in (nearest.word,peer.word) and matched.rank<nearest.rank
            counts["has_visible_cue"]+=1
        pp,B=q(w,role)
        A=t+(1-t)*B
        c=r/A
        observed_shape=A if role_history and shape(role_history[-1])==s else ((1-t)*B if role_history else B)
        assert 0<=c<1 and (c>0)==(r>0)
        a=pp/B
        assert a<=1+1e-10
        forecasts=tuple(conditional_probability(min(1.,a),c,w,x,audit) for x in choices)
        logs=tuple(log2(observed_shape*z) for z in forecasts)
        scores["FULL"].append(logs)
        if w not in stock:
            scores["UNFAMILIAR"].append(logs)
        if active:
            scores["DIVERGENT"].append(logs)
            counts["divergent"]+=1
            counts["active"]+=int(c>0)
            for key,target in zip(("RECENT_TOKEN","CUE_TOKEN","AGE_TOKEN"),choices[1:],strict=True):
                observed=int(w==target)
                base_hit=q(target,role)[0]/B
                assert base_hit<=1+1e-10
                rates=tuple(conditional_probability(min(1.,base_hit),c,target,donor,audit) for donor in choices)
                events[key].append((observed,rates))
            donor_words=set(choices[1:])
            mass=fsum(q(u,role)[0] for u in sorted(donor_words))/B
            union=tuple((1-c)*mass+c*int(x in donor_words) if x is not None else mass for x in choices)
            events["ANY_DONOR"].append((int(w in donor_words),union))
        proof.update(encode([row["locus"],slot,role,ordinal,w not in stock,
                             sha256(w.encode("ascii")).hexdigest(),bool(earlier),age_matched,active,
                             [None if x is None else sha256(x.encode("ascii")).hexdigest() for x in choices]]))
        role_history.append(w)
        latest[stream,s]=w
        if earlier is not None:
            pools[stream,earlier[1],s].append(Donor(line,ordinal,w,earlier[0]))
        written[*source,slot]=w,role
        if i%64==0:
            budget()
    return dict(
        panels={name:dict(n=len(scores[name]),sum=[fsum(x[j] for x in scores[name]) for j in range(len(MODELS))])
                for name in PANELS},
        events={name:dict(n=len(events[name]),obs=sum(x[0] for x in events[name]),
                          expected=[fsum(x[1][j] for x in events[name]) for j in range(len(MODELS))])
                for name in EVENTS},
        selection=dict(counts),identity_sha256=proof.hexdigest())


def score_panel(book,name,seed,audit):
    cells={g:x for g,x in book.items() if x["panels"][name]["n"]}
    n=sum(x["panels"][name]["n"] for x in cells.values())
    active=sum(x["selection"].get("active",0) for x in cells.values())
    active_groups=sum(x["selection"].get("active",0)>0 for x in cells.values())
    ready=n>=PANELS[name][0] and len(cells)>=PANELS[name][1]
    if name=="DIVERGENT":
        ready=ready and active>=100 and active_groups>=12
    tests={}
    for i,(label,(a,b)) in enumerate(CONTRASTS.items()):
        values={}
        for g, x in cells.items():
            s=x["panels"][name]
            values[g]=(s["sum"][a]-s["sum"][b])/s["n"]
        tests[label]=memory.infer(values,seed+i,audit,.02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=n,groups=len(cells),active=active,active_groups=active_groups,passes=ready),tests=tests)


def verdict(views):
    if any("panels" not in v for v in views.values()):
        return "UNASSESSABLE_CALIBRATION"
    panels=[v["panels"]["DIVERGENT"] for v in views.values()]
    if any(not v["support"]["passes"] for v in panels):
        return "UNASSESSABLE_DIVERGENT"
    scores=[t["status"] for p in panels for t in p["tests"].values()]
    if all(x=="POSITIVE" for x in scores):
        adequate=all(v["events"][p]["models"]["CUE"]["test"]["status"]=="EQUIVALENT"
                     for v in views.values() for p in EVENTS)
        other=all(v["panels"][p]["tests"][key]["status"] in ("POSITIVE","OPEN","EQUIVALENT")
                  for v in views.values() for p in ("FULL","UNFAMILIAR") for key in CONTRASTS)
        return "CUE_CONDITIONALLY_ADEQUATE" if adequate and other else "CUE_PREDICTIVE_ONLY"
    if all(x=="EQUIVALENT" for x in scores):
        return "PRACTICALLY_EQUIVALENT"
    if all(v["tests"]["CUE_RECENT"]["status"]=="NEGATIVE" for v in panels):
        return "RECENCY_OUTSCORES_CUE"
    return "OPEN_OR_MIXED"


def rate_panel(book, event, seed, audit):
    groups = {g: x["events"][event] for g, x in book.items() if x["events"][event]["n"]}
    n = sum(x["n"] for x in groups.values())
    minimum, n_groups, margin = EVENTS[event]
    assess = n >= minimum and len(groups) >= n_groups
    total = len(groups)
    observed = fsum(x["obs"] / x["n"] for x in groups.values()) / total if total else None
    models = {}
    for j, label in enumerate(MODELS):
        values = {g: (x["obs"] - x["expected"][j]) / x["n"] for g, x in groups.items()}
        test = memory.infer(values, seed + j, audit, margin) if assess else dict(status="UNASSESSABLE")
        estimate = fsum(x["expected"][j] / x["n"] for x in groups.values()) / total if total else None
        models[label] = dict(test=test, estimate=estimate)
    return dict(support=dict(slots=n, groups=total, passes=assess),
                observed=observed, events=sum(x["obs"] for x in groups.values()), models=models)





def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,source=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=material[v]
        assert len(rows)==(5000,12676)[vi]
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        supports={f:joint.calibration_geometry({g:rs for g,rs in groups.items() if folds[g]==(f+1)%5})
                  for f in range(5)}
        frame=dict(calibration_support=supports,words=len(rows),groups=len(groups))
        views[v]=frame
        if not all(x["passes"] for x in supports.values()):
            continue
        book,models={},{}
        for f in range(5):
            cal=(f+1)%5
            train={g for g in groups if folds[g] not in (cal,f)}
            cal_groups={g for g in groups if folds[g]==cal}
            held={g for g in groups if folds[g]==f}
            assert train and cal_groups and held
            subset=[r for r in rows if r["group"] in train]
            q,stock,source_fit=joint.fitted(subset,audit,budget)
            rates=joint.calibrate(groups,supports[f],q,budget)
            models[str(f)]=dict(train=sorted(train),cal=sorted(cal_groups),held=sorted(held),
                                train_slots=len(subset),fit=rates,base=source_fit)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=f))
            for g in sorted(held):
                book[g]=group_record(groups[g],q,stock,rates,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=len(groups[g])))
        assert set(book)==set(groups)
        scores={k:score_panel(book,k,2169000+1000*vi+100*j,audit) for j,k in enumerate(PANELS)}
        rates={k:rate_panel(book,k,2169500+1000*vi+10*j,audit) for j,k in enumerate(EVENTS)}
        frame.update(ledger=book,fits=models,panels=scores,events=rates)
    return dict(outcome=verdict(views),views=views,source_policy_counts=source,protected_access=False)


def qualify():
    joint.qualify()
    assert qualify_donors()["status"]=="CORE_PASS"


def owned_records():
    from random import Random
    from tools import E2159
    rng=Random(2169)
    line_count=Counter()
    parameters={}
    alphabet="abcdefghijklmnoprstuvwxz"
    literal=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in E2159.whole.fixture():
        page=row["locus_id"].rsplit(".",1)[0]
        key=row["view"],page
        line=line_count[key]
        line_count[key]+=1
        if key not in parameters:
            width=rng.choice((4,6,8))
            target=("aiad"+"f"*(width-4),"biib"+"f"*(width-4))
            filler=rng.choice(alphabet)+"ii"+"".join(rng.choices(alphabet,k=width-3))
            if filler in target:
                filler="ciic"+"f"*(width-4)
            parameters[key]=target,filler
        targets,filler=parameters[key]
        tokens,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        for j in range(1,len(tokens)):
            q=filler
            if len(tokens)>=5 and j==2:
                q=("abc","abcde")[line%2]
            elif len(tokens)>=5 and j==3:
                q=targets[line%2]
            tokens[j]=q
            units[j]=[literal[c] for c in q]
            spans[j]=[dict(start=a,end=a+1,code=code,rule_line=1) for a,code in enumerate(units[j])]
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
        assert all(v["panels"]["DIVERGENT"]["support"]["passes"] for v in result["views"].values())
        assert all(v["panels"]["DIVERGENT"]["tests"]["CUE_RECENT"]["status"]=="POSITIVE"
                   and v["panels"]["DIVERGENT"]["tests"]["CUE_AGE"]["status"]=="POSITIVE"
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact conditional probability normalization and causal age-matched policies",
           "full strict invented geometry, active rates and planted contextual older matches",
           "independent held score and rate pathways with unchanged source identity"]))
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
