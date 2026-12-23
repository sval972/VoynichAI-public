"""Compare exact fresh-start minima for equally broad beginning and ending edits."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2034 as inventory, E2053 as packing, E2037 as invented, E2067 as seeds

base, page, encode = inventory.base, inventory.page, inventory.encode
bridge, markers = inventory.bridge, inventory.markers
SOURCE, VIEWS, MAPS = inventory.SOURCE, inventory.VIEWS, inventory.MAPS
OUT = "results/E2072"
REG = "data/metadata/E2072_registration.json"
PROTOCOL = "experiments/E2072_MIRRORED_EDGE_ROOTS_PROTOCOL.md"
CODE = "tools/E2072.py"
HARD_SECONDS = 240
ROLES = ("ENDING","BEGINNING")
SCOPES = ("MATCHED_SHAPE","RELAXED")
ESTIMATES = ("FIXED","FREE","ORDER_INCREMENT")
MARGIN = F(3,100)


def allowed(left,right):
    keep=max(0,len(left)-2,len(right)-2)
    return min(len(left),len(right))>=keep and left[:keep]==right[:keep]


def edge_lists(forms,shapes,ending,audit,budget):
    if audit:
        matched=set()
        relaxed=set()
        for a,b in combinations(range(len(forms)),2):
            x,y=forms[a],forms[b]
            if not ending:
                x,y=x[::-1],y[::-1]
            if allowed(x,y):
                relaxed.add((a,b))
                if shapes[a]==shapes[b]:
                    matched.add((a,b))
        budget()
    else:
        prefixes=defaultdict(list)
        for i,form in enumerate(forms):
            word=form if ending else form[::-1]
            for cut in range(min(len(word),2)+1):
                prefixes[word[:len(word)-cut]].append(i)
        relaxed=set()
        for i,group in enumerate(prefixes.values()):
            relaxed.update(combinations(group,2))
            if i%128==0:
                budget()
        matched={(i,j) for i,j in relaxed if shapes[i]==shapes[j]}
    assert matched<=relaxed and all(0<=a<b<len(forms) for a,b in relaxed)
    return [sorted(matched),sorted(relaxed)]


def page_record(rows,widths,units,audit,budget):
    words,roster=seeds.page_roster(rows)
    line=[r[1] for r in roster]
    shapes=[(*widths[w],w.startswith("q"),w.endswith("y")) for w in words]
    maps={}
    for m,mode in zip(MAPS,units,strict=True):
        forms=[mode[w] for w in words]
        assert len(forms)==len(set(forms))
        two=[edge_lists(forms,shapes,ending,audit,budget) for ending in (True,False)]
        measures={}
        for k,(tail,head) in zip(SCOPES,zip(*two,strict=True),strict=True):
            roots=[seeds.seed_roots(line,edges,set(),audit) for edges in (tail,head)]
            end,start=(set(r[-1]) for r in roots)
            disagree=len(end^start)
            intersect=len(end&start)
            measures[k]=dict(edges=[len(tail),len(head)],roots=[list(map(len,r)) for r in roots],
                                    only_ending_root=len(end-start),only_beginning_root=len(start-end),
                                    either_op_root=intersect,disagree=disagree,
                                    proof=sha256(encode([tail,head,roots])).hexdigest())
            assert len(roots[0][-1])-len(roots[1][-1])==len(end-start)-len(start-end)
        for scope0,scope1 in zip(measures["MATCHED_SHAPE"]["roots"],measures["RELAXED"]["roots"],strict=True):
            assert all(a>=b for a,b in zip(scope0,scope1,strict=True))
        maps[m]=measures
    return dict(maps=maps,source_sha=sha256(encode([roster,shapes])).hexdigest(),
                types=len(words),lines=len(rows),words=sum(len(z[2]) for z in rows))


def aggregate(ledger,view,audit,seed):
    panel={}
    for i,scope in enumerate(SCOPES):
        by_group={}
        census=Counter()
        for g,rows in ledger.items():
            counts=Counter()
            for row in rows.values():
                cell=row["maps"][view][scope]
                counts["types"]+=row["types"]
                counts["disagree"]+=cell["disagree"]
                counts["either_op_root"]+=cell["either_op_root"]
                counts["only_ending_root"]+=cell["only_ending_root"]
                counts["only_beginning_root"]+=cell["only_beginning_root"]
                for label,edges,roots in zip(ROLES,cell["edges"],cell["roots"],strict=True):
                    counts[label+"_edges"]+=edges
                    counts[label+"_free"]+=roots[0]
                    counts[label+"_fixed_lines"]+=roots[1]
                    counts[label+"_fixed"]+=roots[-1]
            census.update(counts)
            by_group[g]=counts
        types=census["types"]
        changed=census["disagree"]
        changed_groups=sum(r["disagree"]>0 for r in by_group.values())
        support=dict(types=types,groups=len(by_group),different_roots=changed,different_groups=changed_groups)
        ok=types>=500 and len(by_group)>=20 and changed>=100 and changed_groups>=12
        data=panel[scope]=dict(totals=dict(census),support=support|dict(passes=ok),tests={})
        for j,q in enumerate(ESTIMATES):
            out=data["tests"][q]=dict(status="UNASSESSABLE")
            if ok:
                def differences(row):
                    fixed=row["ENDING_fixed"]-row["BEGINNING_fixed"]
                    free=row["ENDING_free"]-row["BEGINNING_free"]
                    return (fixed,free,fixed-free)[j]
                values={g:packing.pack(F(differences(rows),rows["types"])) for g,rows in by_group.items()}
                effect=inventory.roles.statistic(values,seed+i*10+j,audit,MARGIN)
                out.update(status=inventory.replacement.decision(effect),effect=effect)
    return panel


def verdict(panels):
    results=[p["MATCHED_SHAPE"]["tests"]["FIXED"]["status"] for p in panels]
    if all(s=="POSITIVE" for s in results):
        return "BEGINNING_NEEDS_FEWER_STARTS"
    if all(s=="NEGATIVE" for s in results):
        return "ENDING_NEEDS_FEWER_STARTS"
    if all(s=="EQUIVALENT" for s in results):
        return "MIRRORED_MINIMA_EQUIVALENT"
    return "UNASSESSABLE" if "UNASSESSABLE" in results else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        groups=defaultdict(lambda:defaultdict(list))
        n=0
        for loc,row in sorted(entries[v].items()):
            words=row["tokens"]
            n+=len(words)
            bridge.remember(zip(words,row["units"],strict=True),canonical,inverse)
            groups[row["group"]][row["page"]].append((row["role"]["source_line_start"],loc,words))
        if not owned:
            assert (len(entries[v]),n)==((682,5682),(1575,14251))[vi]
        units=({w:tuple(w) for w in canonical},canonical)
        widths={w:(len(w),len(u)) for w,u in canonical.items()}
        ledger={}
        for g,book in sorted(groups.items()):
            pages={p:page_record(rows,widths,units,audit,budget) for p,rows in sorted(book.items())}
            ledger[g]=pages
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(pages)))
            budget()
        assert sum(z["words"] for rows in ledger.values() for z in rows.values())==n
        panels={m:aggregate(ledger,m,audit,2072000+100*vi+25*i) for i,m in enumerate(MAPS)}
        views[v]=dict(panels=panels,ledger=ledger,strict_lines=len(entries[v]),strict_words=n)
    return dict(outcome=verdict([p for z in views.values() for p in z["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    forms=list(map(tuple,("abcdef","abcdyz","ghcdef","ab","ac","abc","fgh")))
    shapes=[len(x) for x in forms]
    for ending in (True,False):
        a=edge_lists(forms,shapes,ending,False,lambda:None)
        assert a==edge_lists(forms,shapes,ending,True,lambda:None)
        m,r=a
        assert (3,4) in m and (3,4) in r
        assert ((0,1) in m)==ending
        assert ((0,2) in m)==(not ending)
        assert (3,5) not in m
    assert allowed(tuple("ab"),tuple("xy"))
    assert allowed(tuple("ab"),tuple("axz"))
    assert not allowed(tuple("ab"),tuple("xyz"))
    assert not allowed(tuple("ab"),tuple("cdefg"))
    assert allowed(tuple("ab"),tuple("abxy"))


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
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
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
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in invented.fixture():
                tokens,units,spans=(r[k].copy() for k in ("tokens","units","spans"))
                _,line=r["locus_id"].rsplit(".",1)
                rank=int(line)
                if rank>2:
                    continue
                source=("abcde","afghi","aklmn","apqrs","atvwx","azdyz","axexy")
                later=("fbcde","gfghi","hklmn","jpqrs","ltvwx","mzdyz","nxexy")
                for i,word in enumerate((source,later)[rank-1]):
                    tokens[i]=word
                    units[i]=["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in word]
                    spans[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
                f.write(encode(r | dict(tokens=tokens,units=units,spans=spans,
                                        source_line_start=rank,source_line_end=rank)))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["outcome"]=="BEGINNING_NEEDS_FEWER_STARTS"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["mirrored legal unchanged portions, exact shape subset and short words",
                "all exact roots and overlapped support with known beginning advantage",
                "complete normal-path invented archive passes and real receipt"]))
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
