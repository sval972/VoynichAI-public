"""Test paired edge attachment at fixed page stocks and recurrence."""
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

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2072 as mirror

base,page,encode=mirror.base,mirror.page,mirror.encode
bridge,markers,invented=mirror.bridge,mirror.markers,mirror.invented
inventory=mirror.inventory
SOURCE,VIEWS,MAPS=mirror.SOURCE,mirror.VIEWS,mirror.MAPS
OUT="results/E2077"
REG="data/metadata/E2077_registration.json"
PROTOCOL="experiments/E2077_EDGE_CENTER_ASSOCIATION_PROTOCOL.md"
CODE="tools/E2077.py"
HARD_SECONDS=240
MARGIN=F(2,100)
TESTS=("GAP","BEGINNING","ENDING")


def fragments(word):
    return word[2:],word[:-2]


def swapped(a,b):
    return b[:2]+a[2:-2]+b[-2:],a[:2]+b[2:-2]+a[-2:]


def exchange(a,b,known):
    x,y=swapped(a,b)
    if {x,y}=={a,b} and (x,y)==(a,b):
        return "UNCHANGED",x,y
    if x==y or any(q in known and q not in (a,b) for q in (x,y)):
        return "COLLISION",x,y
    return "LEGAL",x,y


def changes(a,b,x,y,existing,audit):
    if audit:
        before=[set(),set()]
        after=[set(),set()]
        for q in existing:
            for axis,k in enumerate(fragments(q)):
                before[axis].add(k)
        for q in (existing-{a,b})|{x,y}:
            for axis,k in enumerate(fragments(q)):
                after[axis].add(k)
        return tuple(len(before[i])-len(after[i]) for i in range(2))
    original=[fragments(q) for q in (a,b)]
    altered=[fragments(q) for q in (x,y)]
    scores=[]
    for i,pool in enumerate(existing):
        step=Counter(k[i] for k in altered)
        step.subtract(k[i] for k in original)
        scores.append(sum(int(pool[k]>0)-int(pool[k]+v>0) for k,v in step.items()))
    return tuple(scores)


def page_map(forms,shape,multiplicity,audit,budget):
    assert len(forms)==len(set(forms))==len(shape)==len(multiplicity)
    known=set(forms)
    groups=defaultdict(list)
    families=defaultdict(set)
    for w,s,count in zip(forms,shape,multiplicity,strict=True):
        families[s].add(w)
        if min(s[:2])>=5:
            groups[s,count].append(w)
    cases=Counter()
    table=Counter()
    state=sha256()
    for (s,count),pool in sorted(groups.items()):
        block=families[s]
        reference=block if audit else [Counter(q[i] for q in map(fragments,block)) for i in range(2)]
        for k,(a,b) in enumerate(combinations(pool,2)):
            if k%128==0:
                budget()
            status,x,y=exchange(a,b,known)
            cases[status]+=1
            u,v=0,0
            if status=="LEGAL":
                assert swapped(x,y)==(a,b)
                u,v=changes(a,b,x,y,reference,audit)
                assert -2<=u<=2 and -2<=v<=2
            table[u,v]+=1
            state.update(encode([a,b,count,status,u,v]))
    assert cases.total()==table.total()
    return dict(cases=dict(cases),moves=[[a,b,n] for (a,b),n in sorted(table.items())],
                proof=state.hexdigest(),roots=[sum(len({fragments(q)[i] for q in block})
                                                    for block in families.values()) for i in range(2)])


def page_record(rows,widths,maps,audit,budget):
    tokens=Counter(w for row in rows for w in row)
    distinct=sorted(tokens)
    shape=[(*widths[w],w.startswith("q"),w.endswith("y")) for w in distinct]
    counts=[tokens[w] for w in distinct]
    return dict(types=len(distinct),tokens=sum(counts),lines=len(rows),
        eligible_types=sum(min(s[:2])>=5 for s in shape),
        modes={m:page_map([form[w] for w in distinct],shape,counts,audit,budget)
               for m,form in zip(MAPS,maps,strict=True)})


def results(ledger,m,audit,seed):
    groups={}
    census=Counter()
    roots=[0,0]
    for g,pages in ledger.items():
        tally=Counter()
        for r in pages.values():
            q=r["modes"][m]
            census.update(q["cases"])
            for a,b,n in q["moves"]:
                tally[a,b]+=n
            roots=[u+v for u,v in zip(roots,q["roots"],strict=True)]
        if tally:
            groups[g]=tally
    panel=dict(tests={},cases=dict(census),roots=roots)
    for i,k in enumerate(TESTS):
        def delta(a,b):
            return (b-a,a,b)[i]
        mobile={g:sum(n for (a,b),n in q.items() if delta(a,b)) for g,q in groups.items()}
        groups_changing=sum(v>0 for v in mobile.values())
        moved=sum(mobile.values())
        ok=census.total()>=500 and len(groups)>=15 and moved>=50 and groups_changing>=10
        t=panel["tests"][k]=dict(status="UNASSESSABLE",
            support=dict(pairs=census.total(),groups=len(groups),
                         changing=moved,groups_changing=groups_changing,passes=ok))
        if ok:
            values={}
            for g,q in groups.items():
                z=F(sum(delta(a,b)*n for (a,b),n in q.items()),2*q.total())
                values[g]=[z,z]
            e=inventory.roles.statistic(values,seed+i,audit,MARGIN)
            t.update(effect=e,status=inventory.replacement.decision(e))
    return panel


def verdict(panels):
    d=[p["tests"]["GAP"]["status"] for p in panels]
    if d==["POSITIVE"]*4:
        return "ATTACHMENT_INCREASES_GAP"
    if d==["NEGATIVE"]*4:
        return "ATTACHMENT_DECREASES_GAP"
    if d==["EQUIVALENT"]*4:
        return "SMALL_ATTACHMENT_RESIDUAL"
    return "UNASSESSABLE" if "UNASSESSABLE" in d else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        groups=defaultdict(lambda:defaultdict(list))
        n=0
        for row in entries[v].values():
            words=row["tokens"]
            n+=len(words)
            bridge.remember(zip(words,row["units"],strict=True),canonical,inverse)
            groups[row["group"]][row["page"]].append(words)
        if not owned:
            assert (len(entries[v]),n)==((682,5682),(1575,14251))[vi]
        maps=({w:tuple(w) for w in canonical},canonical)
        widths={w:(len(w),len(u)) for w,u in canonical.items()}
        ledger={}
        for g,book in sorted(groups.items()):
            ledger[g]={p:page_record(r,widths,maps,audit,budget) for p,r in sorted(book.items())}
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(book)))
        panels={m:results(ledger,m,audit,2077000+100*vi+25*i) for i,m in enumerate(MAPS)}
        views[v]=dict(ledger=ledger,panels=panels,strict_lines=len(entries[v]),strict_words=n)
    return dict(outcome=verdict([p for v in views.values() for p in v["panels"].values()]),
        views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    a,b,c=map(tuple,("aacxx","bbdvv","ddcxx"))
    known={a,b,c}
    mode,x,y=exchange(a,b,known)
    assert mode=="LEGAL" and swapped(x,y)==(a,b)
    assert (a[2:-2],b[2:-2])==(x[2:-2],y[2:-2])
    assert Counter(q[:2]+q[-2:] for q in (a,b))==Counter(q[:2]+q[-2:] for q in (x,y))
    assert changes(a,b,x,y,known,True)==(-1,0)
    before=[Counter(fragments(q)[i] for q in known) for i in range(2)]
    assert changes(a,b,x,y,before,False)==(-1,0)
    assert exchange(a,b,known|{x})[0]=="COLLISION"
    assert exchange(a,tuple("aadxx"),known)[0]=="UNCHANGED"
    s=(5,5,False,False)
    for sizes,seen in (([1,1,1],3),([1,2,3],0)):
        p=page_map([a,b,c],[s]*3,sizes,False,lambda:None)
        assert p==page_map([a,b,c],[s]*3,sizes,True,lambda:None)
        assert sum(p["cases"].values())==seen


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
        choices=("aacxx","bbdvv","ddcxx","liwkk","momnn","njbmm","pzrww",
                 "bbzxx","ccdmm","ddzxx","fiwkk","ramjj","sjbrr","czrgg",
                 "aasxx","bbtvv","ddsxx","lfwkk","fomnn","nbbmm","izrww")
        alphabet={c:"A"+"123456789abcdefghijklmnopq"[i] for i,c in enumerate("abcdefghijklmnopqrstuvwxyz")}
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in invented.fixture():
                rank=int(r["locus_id"].rsplit(".",1)[1])
                if rank>3:
                    continue
                words=list(choices[(rank-1)*7:rank*7])
                units=[[alphabet[c] for c in w] for w in words]
                spans=[[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(w)] for w in units]
                f.write(encode(r|dict(tokens=words,units=units,spans=spans,
                                   source_line_start=rank,source_line_end=rank)))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(p["tests"]["GAP"]["support"]["passes"]
                   for v in result["views"].values() for p in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["whole edge bundle swaps, inverse orbit and fixed center inventories",
            "exact rooted change against small enumeration, collision, multiplicity and immobility guards",
            "complete invented normal launcher, mobility gate and independent audit"]))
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
