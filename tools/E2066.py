"""Measure earlier recorded short-parent availability at each long form's first occurrence."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations, product
from math import comb, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2034 as previous, E2058 as inventory, E2053 as packing, E2037 as invented

base,page,encode=previous.base,previous.page,previous.encode
bridge,markers=previous.bridge,previous.markers
SOURCE,VIEWS,MAPS=previous.SOURCE,previous.VIEWS,previous.MAPS
OUT="results/E2066"
REG="data/metadata/E2066_registration.json"
PROTOCOL="experiments/E2066_EARLIER_TYPE_AVAILABILITY_PROTOCOL.md"
CODE="tools/E2066.py"
HARD_SECONDS=300
MODES=("REPLACE","INSERT")
MARGIN=F(1,50)
PARENT, CHILD, BOTH = 1, 2, 3


def band(n):
    return 0 if n<=6 else 1 if n<=10 else 2


def law(masks, strata, audit):
    by=defaultdict(Counter)
    for s,m in zip(strata,masks,strict=True):
        by[s][m]+=1
    seen=Counter()
    chance=[F(0)]*3
    survival=F(1)
    for s in strata:
        if audit:
            survival=prod((F(comb(c[0],seen[k]),comb(c.total(),seen[k]))
                           for k,c in sorted(by.items())),start=F(1))
        if not survival:
            break
        counts=by[s]
        remaining=counts.total()-seen[s]
        assert remaining>0
        for kind in (PARENT,CHILD,BOTH):
            chance[kind-1]+=survival*F(counts[kind],remaining)
        if not audit:
            survival*=F(counts[0]-seen[s],remaining)
        seen[s]+=1
    assert sum(chance)==1 and all(0<=p<=1 for p in chance)
    return chance


def first_of(masks):
    return next(m for m in masks if m)


def page_record(lines, units, audit, budget):
    lines=sorted(lines)
    assert len(lines)==len({x[0] for x in lines})
    widths=[len(words) for _,_,words in lines]
    bands=list(map(band,widths))
    indexes=defaultdict(set)
    for i,(_,_,ws) in enumerate(lines):
        for word in set(ws):
            indexes[word].add(i)
    vocabulary=sorted(indexes)
    word_ids=[sha256(encode(w)).hexdigest() for w in vocabulary]
    out={}
    for m,form in zip(MAPS,units,strict=True):
        parents=defaultdict(set)
        for a,b,mode in inventory.linked([form[w] for w in vocabulary],audit,budget):
            parents[b,mode].add(a)
        selected=[]
        for (b,mode),group in sorted(parents.items()):
            child=indexes[vocabulary[b]]
            parent=set().union(*(indexes[vocabulary[a]] for a in group))
            masks=[int(i in parent)+2*int(i in child) for i in range(len(lines))]
            first=first_of(masks)
            primary=law(masks,bands,audit)
            exact=law(masks,widths,audit)
            assert primary[first-1]>0 and exact[first-1]>0
            assert not (0<exact[0]<1) or 0<primary[0]<1
            selected.append([word_ids[b],mode,first,len(group),len(parent),len(child),masks,
                             [str(x) for x in primary],[str(x) for x in exact]])
            budget()
        out[m]=selected
    return dict(lines=[[sha256(encode((rank,locus))).hexdigest(),n]
                       for (rank,locus,_),n in zip(lines,widths,strict=True)],
                vocabulary=len(vocabulary),tables=out)


def add_record(counts, row):
    counts["qualified"]+=1
    counts["earlier"]+=row[2]==PARENT
    counts["child_first"]+=row[2]==CHILD
    counts["tied"]+=row[2]==BOTH


def test(samples, audit, seed):
    choices=sum(len(z) for z in samples.values())
    ng=len(samples)
    result=dict(status="UNASSESSABLE",support=dict(choices=choices,groups=ng,
                             passes=choices>=100 and ng>=15))
    if result["support"]["passes"]:
        points={g:packing.pack(sum(z)/len(z)) for g,z in samples.items()}
        effect=previous.roles.statistic(points,seed,audit,MARGIN)
        result.update(status=previous.replacement.decision(effect),effect=effect)
    return result


def assessment(ledger, m, audit, seed):
    named=("REPLACE_BANDED","INSERT_BANDED","REPLACE_EXACT","INSERT_EXACT",
           "REPLACE_BANDS_ON_EXACT","INSERT_BANDS_ON_EXACT","REPLACE_MINUS_INSERT")
    evidence={k:defaultdict(list) for k in named}
    totals={k:Counter(qualified=0,earlier=0,child_first=0,tied=0) for k in MODES}
    matched=0
    for g,pages in ledger.items():
        for p,row in pages.items():
            in_both=defaultdict(dict)
            for entry in row["tables"][m]:
                child,k,status,_,_,_,_,wide,exact=entry
                kind=MODES[k]
                add_record(totals[kind],entry)
                a,b=F(wide[0]),F(exact[0])
                earlier=int(status==PARENT)
                if 0<a<1:
                    d=earlier-a
                    evidence[kind+"_BANDED"][g].append(d)
                    in_both[child][k]=d
                if 0<b<1:
                    evidence[kind+"_EXACT"][g].append(earlier-b)
                    evidence[kind+"_BANDS_ON_EXACT"][g].append(earlier-a)
            for dispositions in in_both.values():
                if len(dispositions)==2:
                    matched+=1
                    evidence["REPLACE_MINUS_INSERT"][g].append(dispositions[0]-dispositions[1])
    panels={k:test(evidence[k],audit,seed+i) for i,k in enumerate(named)}
    assert matched==panels["REPLACE_MINUS_INSERT"]["support"]["choices"]
    coverage={}
    for key,values in totals.items():
        n=values["qualified"]
        assert n==sum(values[k] for k in ("earlier","child_first","tied"))
        coverage[key]=dict(counts=dict(values),strict_upper=float(F(values["earlier"],n)) if n else None,
                           ties_allowed_upper=float(F(values["earlier"]+values["tied"],n)) if n else None)
    return dict(panels=panels,observable_ceiling=coverage)


def verdict(panels):
    statuses=[p["panels"]["REPLACE_BANDED"]["status"] for p in panels]
    if all(s=="POSITIVE" for s in statuses):
        return "EARLIER_REPLACEMENT_EXCESS"
    if all(s=="NEGATIVE" for s in statuses):
        return "EARLIER_REPLACEMENT_DEFICIT"
    if all(s=="EQUIVALENT" for s in statuses):
        return "BANDED_EQUIVALENCE"
    return "UNASSESSABLE" if "UNASSESSABLE" in statuses else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        groups=defaultdict(lambda:defaultdict(list))
        canonical,inverse={},{}
        for loc,row in sorted(entries[v].items()):
            words=row["tokens"]
            bridge.remember(zip(words,row["units"],strict=True),canonical,inverse)
            groups[row["group"]][row["page"]].append((row["role"]["source_line_start"],loc,tuple(words)))
        units=({w:tuple(w) for w in canonical},canonical)
        nwords=sum(len(r["tokens"]) for r in entries[v].values())
        if not owned:
            assert (len(entries[v]),nwords)==((682,5682),(1575,14251))[vi]
        ledger={}
        for g,book in sorted(groups.items()):
            pages={}
            for p,lines in sorted(book.items()):
                pages[p]=page_record(lines,units,audit,budget)
            ledger[g]=pages
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(pages)))
        assert sum(n for book in ledger.values() for r in book.values() for _,n in r["lines"])==nwords
        panels={m:assessment(ledger,m,audit,2066000+100*vi+10*i) for i,m in enumerate(MAPS)}
        views[v]=dict(panels=panels,ledger=ledger,strict_lines=len(entries[v]),strict_words=nwords)
    return dict(outcome=verdict([p for z in views.values() for p in z["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def enumerate_reference(masks, strata):
    choices={s:[m for m,k in zip(masks,strata,strict=True) if k==s] for s in set(strata)}
    counts=Counter()
    for item in product(*(permutations(choices[s]) for s in sorted(choices))):
        rows={s:iter(q) for s,q in zip(sorted(choices),item,strict=True)}
        key=first_of(next(rows[s]) for s in strata)
        counts[key]+=1
    return [F(counts[k],counts.total()) for k in (PARENT,CHILD,BOTH)]


def qualify():
    for m,s in (([1,2,1,0,3,0],[0,1,0,1,0,1]),([3,2,0,1],[1,0,0,2]),
                ([1,2,0,0],[0,0,0,0]),([2,0,3,1,2,0],[1,2,1,2,1,2])):
        ref=enumerate_reference(m,s)
        assert law(m,s,True)==ref==law(m,s,False)
    assert law([1,2,1,2],[0]*4,False)==[F(1,2),F(1,2),F(0)]
    assert law([1,2,1,2],[0,1,2,3],True)==[F(1),F(0),F(0)]
    assert law([3,0,0],[0,0,0],True)==[F(0),F(0),F(1)]
    assert test({},True,2066000)["status"]=="UNASSESSABLE"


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
                index=int(line)
                max_lines=8 if r["source"]=="ZL" else 18
                chosen=(("abx","cdy","efz","ghk","mnq","rst","xwx") if index<=max_lines//2 else
                        ("atux","cavy","eprz","gsik","mnqq","rsat","xwwx"))
                for i,word in enumerate(chosen):
                    tokens[i]=word
                    units[i]=["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in word]
                    spans[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
                f.write(encode(r | dict(tokens=tokens,units=units,spans=spans,
                                        source_line_start=index,source_line_end=index)))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["outcome"]=="EARLIER_REPLACEMENT_EXCESS"
        assert all(x["panels"]["INSERT_BANDED"]["status"]=="POSITIVE"
                   for v in result["views"].values() for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exhaustive small blocked row orders and exact survival agreement",
                "first short, first longer, tied and immobile event accounting",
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
