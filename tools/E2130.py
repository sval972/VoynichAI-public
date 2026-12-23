"""Test direction of closed literal sign paths at exact outer pairs and positions."""
from collections import defaultdict, Counter
from math import fsum
import numpy as np
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2119 as cuts, E2109 as position

fixed, grouped, memory = cuts.fixed, cuts.grouped, cuts.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
OUT = "results/E2130"
REG = "data/metadata/E2130_registration.json"
PROTOCOL = "experiments/E2130_CLOSED_SIGN_PATH_DIRECTION_PROTOCOL.md"
CODE = "tools/E2130.py"
PANELS = {"FULL":(150,15),"MATCHED_STOCK":(100,15),"UNFAMILIAR":(100,15)}
MODELS = ("ONE","POSITION","POSITION_ONE","POSITION_TWO","FAIR")
CONTRASTS = {"DIRECTION_OVER_POSITION":(2,1),"DIRECTION_PLUS_POSITION_OVER_FAIR":(2,4),
             "ONE_OVER_FAIR":(0,4),"POSITION_OVER_FAIR":(1,4),"LONGER_OVER_ONE":(3,2)}


def alternate(word):
    if len(word)<6:
        return None,None,"short"
    counts=Counter(word[1:-1])
    highest=max(counts.values())
    if highest<2:
        return None,None,"no_repeat"
    anchor=min(c for c,n in counts.items() if n==highest)
    left=word.index(anchor,1,len(word)-1)
    right=word.rindex(anchor,1,len(word)-1)
    middle=word[left+1:right]
    if middle==middle[::-1]:
        return None,None,"palindromic"
    return word[:left+1]+middle[::-1]+word[right:],(left,right),"mobile"


def undirected(word):
    return Counter(tuple(sorted((a,b))) for a,b in zip(word,word[1:]))


def closed_log_odds(tape,log_one):
    return fsum(log_one[a,b]-log_one[b,a] for a,b in zip(tape,tape[1:]))


def fit(rows,audit,budget):
    alphabet,index=cuts.fixed.typed.ALPHABET,cuts.fixed.typed.INDEX
    distinct={r["word"] for r in rows}
    by_role=defaultdict(list)
    for r in rows:
        by_role[r["role"]].append(tuple(index[c] for c in r["word"]))
    models={}
    for role,tapes in sorted(by_role.items()):
        start,laws=grouped.transitions(tapes,alphabet,audit)
        background,widths=position.position_fit(tapes,len(alphabet),audit)
        models[role]=(np.log2(start),np.log2(laws),background,widths)
        budget()

    def score(a,b,role,interval):
        seq,foil=([index[c] for c in w] for w in (a,b))
        start,laws,bg,table=models[role]
        width=len(seq)
        pos=table.get(width)
        def p(tape):
            middle=tape[2:-2]
            if pos is None:
                return fsum(bg[x] for x in middle)
            return fsum(pos[i,x] for i,x in enumerate(middle))
        def complete(tape,which):
            marked=(len(start),*tape,len(start))
            return float(start[tape[0]])+fsum(laws[which,x,y,z] for x,y,z in zip(marked,marked[1:],marked[2:]))
        lo,hi=interval
        delta=p(seq)-p(foil)
        full=complete(seq,0)-complete(foil,0)
        local=closed_log_odds(seq[lo:hi+1],laws[0,0])
        assert abs(full-local)<1e-10
        short=full if audit else local
        long=complete(seq,1)-complete(foil,1)
        z=np.array((short,delta,delta+short,delta+long,0.))
        bits=-np.logaddexp2(0.,-z)
        assert np.all(np.isfinite(bits)) and bits[-1]==-1.
        hits=np.where(z>1e-10,1.,np.where(z<-1e-10,0.,.5))
        return tuple(bits),tuple(hits)
    return score,distinct,dict(roles={k:len(t) for k,t in by_role.items()},
                              stock_hash=sha256(encode(sorted(distinct))).hexdigest())


def measure(rows,scorer,stock,audit,budget):
    sums=defaultdict(list)
    census=Counter()
    proof=sha256()
    for i,r in enumerate(rows):
        if i%128==0:
            budget()
        word=r["word"]
        other,anchors,status=alternate(word)
        census[status]+=1
        if other is None:
            continue
        assert alternate(other)==(word,anchors,status)
        lo,hi=anchors
        assert (word[:2],word[-2:])==(other[:2],other[-2:])
        assert word[:lo+1]==other[:lo+1] and word[hi:]==other[hi:] and word[lo]==word[hi]
        assert Counter(word)==Counter(other) and undirected(word)==undirected(other)
        bits,hits=scorer(word,other,r["role"],anchors)
        item=(bits,hits)
        sums["FULL"].append(item)
        known=(word in stock,other in stock)
        if known[0]==known[1]:
            sums["MATCHED_STOCK"].append(item)
        if not any(known):
            sums["UNFAMILIAR"].append(item)
        proof.update(encode([r["locus"],r["i"],len(word),anchors,known,
            sha256(encode(sorted((word,other)))).hexdigest()]))
    assert sum(census.values())==len(rows)
    out={}
    for panel in PANELS:
        t=sums[panel]
        out[panel]=dict(n=len(t),scores=[fsum(z[0][i] for z in t) for i in range(len(MODELS))],
                          hits=[fsum(z[1][i] for z in t) for i in range(len(MODELS))])
    assert census["mobile"]==out["FULL"]["n"]
    return dict(panels=out,census={k:census[k] for k in ("short","no_repeat","palindromic","mobile")},
                words=len(rows),identity_sha256=proof.hexdigest())


def assess(book,panel,seed,audit):
    known={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n,groups=sum(z["n"] for z in known.values()),len(known)
    minimum,mingroups=PANELS[panel]
    supported=n>=minimum and groups>=mingroups
    tests={}
    for j,(name,(i,k)) in enumerate(CONTRASTS.items()):
        score={g:(r["scores"][i]-r["scores"][k])/r["n"] for g,r in known.items()}
        tests[name]=memory.infer(score,seed+j,audit,cuts.MARGIN) if supported else dict(status="UNASSESSABLE")
    acc=[fsum(r["hits"][i]/r["n"] for r in known.values())/groups for i in range(len(MODELS))] if groups else []
    return dict(support=dict(slots=n,groups=groups,passes=supported),tests=tests,accuracy=acc)


def verdict(views):
    data=[r["panels"]["FULL"]["tests"] for r in views.values()]
    scope=tuple(v["DIRECTION_OVER_POSITION"]["status"] for v in data)
    whole=tuple(v["DIRECTION_PLUS_POSITION_OVER_FAIR"]["status"] for v in data)
    pos=tuple(v["POSITION_OVER_FAIR"]["status"] for v in data)
    if "UNASSESSABLE" in scope:
        return "UNASSESSABLE"
    if scope==whole==("POSITIVE",)*2:
        return "DIRECTED_SIGN_PATH_GAIN"
    if scope==("NEGATIVE",)*2 and pos==("POSITIVE",)*2:
        return "POSITION_LAW_FAVORED"
    if scope==("EQUIVALENT",)*2 and pos==("POSITIVE",)*2:
        return "POSITION_SUFFICIENCY"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    recorded=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=recorded[v]
        assert len(rows)==(5000,12676)[vi]
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book,fits={},{}
        for h in range(5):
            build=[r for r in rows if r["fold"]!=h]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==h}
            assert train and held and not train&held and train|held==set(groups)
            model,stock,evidence=fit(build,audit,budget)
            fits[str(h)]=dict(train=sorted(train),held=sorted(held),train_slots=len(build),fit=evidence)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=measure(groups[g],model,stock,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["census"]["mobile"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2130000+1000*vi+100*j,audit)
                             for j,p in enumerate(PANELS)},ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from itertools import product
    counts=Counter()
    assert alternate("qabcay")==("qacbay",(1,4),"mobile")
    for n in range(6,10):
        for mid in map("".join,product("abc",repeat=n-2)):
            word="q"+mid+"y"
            foil,bounds,status=alternate(word)
            if foil is None:
                continue
            counts["mobile"]+=1
            assert word!=foil and undirected(word)==undirected(foil)
            assert alternate(foil)==(word,bounds,status)
    assert counts["mobile"]>500
    und=np.array([[5,2,1],[2,3,4],[1,4,1]],dtype=float)
    reversible=und/und.sum(axis=1,keepdims=True)
    assert abs(closed_log_odds((0,1,2,0),np.log2(reversible)))<1e-12
    directed=np.array([[.13,.70,.17],[.17,.13,.70],[.70,.17,.13]])
    a=closed_log_odds((0,1,2,0),np.log2(directed))
    b=closed_log_odds((0,2,1,0),np.log2(directed))
    assert a>3. and abs(a+b)<1e-12
    assert assess({},"FULL",2130000,True)["tests"]["DIRECTION_OVER_POSITION"]["status"]=="UNASSESSABLE"


def owned_records():
    templates=("qabcay","dabcay","qabcar","qacbar","dabcaa","qbcaby")
    for row,split,folds in grouped.owned_records():
        tokens=list(row["tokens"])
        units=list(row["units"])
        spans=list(row["spans"])
        off=int(row["locus_id"].rsplit(".",1)[1])
        for i in range(1,len(tokens)):
            if (i+off)%2==0:
                word=templates[(i+off)%len(templates)]
                codes=["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in word]
                tokens[i]=word
                units[i]=codes
                spans[i]=[dict(start=j,end=j+1,code=k,rule_line=1) for j,k in enumerate(codes)]
        yield row|dict(tokens=tokens,units=units,spans=spans),split,folds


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
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("FULL",))
                   for v in result["views"].values())
        assert all(v["panels"]["MATCHED_STOCK"]["support"]["slots"] > 0 for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["closed-path reversal with exact outer pairs and undirected adjacency",
                     "independent complete stopped products and local directed cycle odds",
                     "detailed balance, directed cycle, symmetric selection and both invented routes"]))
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
