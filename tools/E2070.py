"""Test the minimum order cost across whole-page readings on paired layouts."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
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
OUT = "results/E2070"
REG = "data/metadata/E2070_registration.json"
PROTOCOL = "experiments/E2070_PAIRED_PAGE_ORDER_FLOOR_PROTOCOL.md"
CODE = "tools/E2070.py"
HARD_SECONDS = 240
CONTRASTS = ("PAGE_CHOICE_FLOOR","LINE_CHOICE_FLOOR","PAGE_CHOICE_RANGE","DISAGREEING_PAGE_FLOOR")
MARGIN = F(3,100)


def original_rank(row):
    return row["role"]["source_line_start"]


def compare_shape(left,right):
    if len(left["tokens"])!=len(right["tokens"]):
        return "COUNT"
    assert len(left["tokens"])==len(left["units"])==len(right["units"])
    if list(map(len,left["tokens"]))!=list(map(len,right["tokens"])):
        return "TYPED_WIDTH"
    if list(map(len,left["units"]))!=list(map(len,right["units"])):
        return "CANONICAL_WIDTH"
    return "MATCHED"


def roots(lines, forms, audit, budget):
    words,roster=seeds.page_roster(lines)
    ledger=[]
    for surface in forms:
        graph=seeds.GRAPH.edges({i:surface[w] for i,w in enumerate(words)},audit,budget)
        proof=seeds.seed_roots([r[1] for r in roster],graph,set(),audit)
        ledger.append(dict(types=len(words),edges=len(graph),starts=list(map(len,proof)),
                         graph_sha=sha256(encode([roster,sorted(graph),proof])).hexdigest()))
    return ledger


def pairing(entries,forms,audit,budget,checkpoint):
    x,y=(entries[v] for v in VIEWS)
    counts=Counter(only_zl=len(x.keys()-y.keys()),only_it=len(y.keys()-x.keys()))
    groups=defaultdict(lambda:defaultdict(dict))
    if audit:
        keys=[name for name in sorted(x.keys()|y.keys()) if name in x and name in y]
    else:
        keys=sorted(x.keys()&y.keys())
    for loc in keys:
        left,right=x[loc],y[loc]
        assert (left["group"],left["page"])==(right["group"],right["page"])
        counts["shared_lines"]+=1
        status=compare_shape(left,right)
        counts["lines_"+status]+=1
        if status=="MATCHED":
            groups[left["group"]][left["page"]][loc]=(left,right)
        budget()
    ledger={}
    for g,book in sorted(groups.items()):
        sealed=ledger[g]={}
        for p,linked in sorted(book.items()):
            n=len(linked)
            assert n>0
            order=[sorted(linked,key=lambda l:original_rank(linked[l][axis])) for axis in (0,1)]
            assert all(len({original_rank(pair[i]) for pair in linked.values()})==n for i in (0,1))
            if n<3:
                counts["short_pages"]+=1
                counts["short_page_lines"]+=n
                continue
            if order[0]!=order[1]:
                counts["order_disagreement_pages"]+=1
                counts["order_disagreement_lines"]+=n
                continue
            roster=[linked[l] for l in order[0]]
            words=sum(len(pair[0]["tokens"]) for pair in roster)
            diff=sum(sum(a!=b for a,b in zip(x["tokens"],y["tokens"],strict=True)) for x,y in roster)
            layers=[]
            for axis,v in enumerate(VIEWS):
                lines=[(original_rank(r[axis]),loc,r[axis]["tokens"])
                       for loc,r in zip(order[axis],roster,strict=True)]
                layers.extend(roots(lines,forms[v],audit,budget))
            by_map=[z["starts"] for z in layers]
            ordered=[b-a for a,_,b in by_map]
            line_only=[b-a for a,b,_ in by_map]
            row=sealed[p]=dict(lines=n,words=words,differing_slots=diff,layers=layers,
                       fixed_floor=min(ordered),fixed_ceiling=max(ordered),line_floor=min(line_only),
                       roster_sha=sha256(encode([order[0],[list(map(len,z[0]["tokens"])) for z in roster],
                                                 [list(map(len,z[0]["units"])) for z in roster]])).hexdigest())
            counts["pages"]+=1
            counts["lines"]+=n
            counts["words"]+=words
            counts["differing_slots"]+=diff
            counts["differing_pages"]+=int(diff>0)
            budget()
        checkpoint(dict(stage="GROUP_COMPLETE",group=g,pages=len(sealed)))
    assert counts["lines_MATCHED"]==counts["lines"]+counts["short_page_lines"]+counts["order_disagreement_lines"]
    assert counts["shared_lines"]==sum(counts["lines_"+c] for c in ("MATCHED","COUNT","TYPED_WIDTH","CANONICAL_WIDTH"))
    return ledger,dict(counts)


def statistic(books, field, i, audit, discordant):
    subset={g:[p for p in pages.values() if not discordant or p["differing_slots"]]
            for g,pages in books.items()}
    chosen={g:rows for g,rows in subset.items() if rows}
    positions=sum(r["words"] for pages in chosen.values() for r in pages)
    pages=sum(map(len,chosen.values()))
    disagreements=sum(r["differing_slots"] for chunk in chosen.values() for r in chunk)
    if discordant:
        ok=positions>=600 and len(chosen)>=8 and pages>=12 and disagreements>=40
    else:
        ok=positions>=1000 and len(chosen)>=15
    support=dict(groups=len(chosen),pages=pages,positions=positions,differing_slots=disagreements,passes=ok)
    panel=dict(status="UNASSESSABLE",support=support)
    total=0
    def numerator(r):
        return r["fixed_ceiling"]-r["fixed_floor"] if field=="range" else r[field]
    for group in chosen.values():
        total+=sum(numerator(row) for row in group)
    panel["exact_numerator"]=total
    if ok:
        values={g:packing.pack(F(sum(numerator(r) for r in z),sum(r["words"] for r in z)))
                for g,z in chosen.items()}
        effect=inventory.roles.statistic(values,2070000+i,audit,MARGIN)
        panel.update(status=inventory.replacement.decision(effect),effect=effect)
    return panel


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    forms={}
    census={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        for row in entries[v].values():
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
        forms[v]=({w:tuple(w) for w in canonical},canonical)
        words=sum(len(r["tokens"]) for r in entries[v].values())
        census[v]=[len(entries[v]),words]
        if not owned:
            assert tuple(census[v])==((682,5682),(1575,14251))[vi]
    books,counts=pairing(entries,forms,audit,budget,checkpoint)
    fields=("fixed_floor","line_floor","range","fixed_floor")
    panels={k:statistic(books,field,i,audit,i==3)
            for i,(k,field) in enumerate(zip(CONTRASTS,fields,strict=True))}
    return dict(outcome=panels["PAGE_CHOICE_FLOOR"]["status"],panels=panels,ledger=books,coverage=counts,
                strict_census=census,source_policy_counts=policy,protected_access=False)


def qualify():
    s={"tokens":["a","xx"],"units":[["1"],["1","2"]]}
    assert compare_shape(s,dict(tokens=["b","xy"],units=[["a"],["b","y"]]))=="MATCHED"
    assert compare_shape(s,dict(tokens=["c","tt"],units=[["c"],["gh"]]))=="CANONICAL_WIDTH"
    assert compare_shape(s,dict(tokens=["d","wwz"],units=[["d"],["w","z"]]))=="TYPED_WIDTH"
    assert compare_shape(s,dict(tokens=["e"],units=[["e"]]))=="COUNT"
    page={"words":99,"fixed_floor":20,"line_floor":18,"fixed_ceiling":21,"differing_slots":4}
    universe={str(g):{str(g):page} for g in range(21)}
    a=statistic(universe,"fixed_floor",0,False,False)
    assert a==statistic(universe,"fixed_floor",0,True,False) and a["status"]=="POSITIVE"
    assert statistic(universe,"range",2,True,False)["status"]=="EQUIVALENT"
    assert statistic({},"fixed_floor",0,False,True)["status"]=="UNASSESSABLE"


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
                folio,line=r["locus_id"].rsplit(".",1)
                rank=int(line)
                if rank>3:
                    continue
                triplet=(("abc","add","xyg","xef","xeg","mnq","rst"),
                         ("abd","ddd","xyg","xef","xeg","mnq","rst"),
                         ("abc","add","xyg","xef","xeg","mnq","rst"))
                for i,word in enumerate(triplet[rank-1]):
                    if r["source"]=="IT" and word=="xyg":
                        word="xzg"
                    if r["source"]=="IT" and rank==3 and i==0 and folio=="f700r":
                        word="abcd"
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
        assert result["outcome"]=="POSITIVE"
        assert result["panels"]["DISAGREEING_PAGE_FLOOR"]["status"]=="POSITIVE"
        assert result["coverage"]["lines_TYPED_WIDTH"]==1 and result["coverage"]["short_pages"]==1
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["same line counts and both widths checked before native graph scoring",
                "exact lower and upper page-choice values and documented refusals",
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
