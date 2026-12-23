"""Match distinct edge relatives over two intact-line distances."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2034 as inventory, E2037 as invented, E2068 as neighbor

base, page, encode = inventory.base, inventory.page, inventory.encode
bridge, markers = inventory.bridge, inventory.markers
SOURCE, VIEWS, MAPS = inventory.SOURCE, inventory.VIEWS, inventory.MAPS
OUT = "results/E2074"
REG = "data/metadata/E2074_registration.json"
PROTOCOL = "experiments/E2074_MIRRORED_LINE_LOCALITY_PROTOCOL.md"
CODE = "tools/E2074.py"
HARD_SECONDS = 240
MODES = ("BEGINNING","ENDING","BEGINNING_ENDING","EXACT")
GRID = 10**12
MARGIN = F(2,1000)


def line_shapes(words,canonical,form,audit):
    result=defaultdict(list)
    for i,w in enumerate(words[1:],1):
        typed,units=len(w),len(canonical[w])
        if min(typed,units)>=3:
            result[(int(i==len(words)-1),typed,units,w.startswith("q"),w.endswith("y"))].append(form[w])
    if audit:
        return result
    packed={}
    for shape,words in result.items():
        packed[shape]=(len(words),Counter(words),Counter(w[2:] for w in words),
                       Counter(w[:-2] for w in words))
    return packed


def match_counts(left,right,audit):
    counts={}
    for shape in sorted(left.keys()&right.keys()):
        x,y=left[shape],right[shape]
        if audit:
            all_pairs=len(x)*len(y)
            exact=head=tail=0
            for u,v in product(x,y):
                if u==v:
                    exact+=1
                else:
                    head+=u[2:]==v[2:]
                    tail+=u[:-2]==v[:-2]
        else:
            def dot(a,b):
                return sum(a[k]*b[k] for k in a.keys()&b.keys())
            all_pairs=x[0]*y[0]
            exact=dot(x[1],y[1])
            head=dot(x[2],y[2])-exact
            tail=dot(x[3],y[3])-exact
        assert 0<=exact<=all_pairs and 0<=head<=all_pairs-exact and 0<=tail<=all_pairs-exact
        counts[shape]=[all_pairs,exact,head,tail]
    return counts


def ratios(counts):
    n,exact,h,t=counts
    m=n-exact
    return (F(h,m) if m else None,F(t,m) if m else None,
            F(h-t,m) if m else None,F(exact,n))


def reference(pair_tables):
    by_shape=defaultdict(list)
    for counts in pair_tables:
        for shape,row in counts.items():
            by_shape[shape].append(row)
    return {shape:(ratios([sum(column) for column in zip(*rows,strict=True)]),
                   tuple(len({f for f in column if f is not None})>1
                         for column in zip(*map(ratios,rows),strict=True)))
            for shape,rows in sorted(by_shape.items())}


def pair_record(observed,refs):
    denominators=[0,0]
    hits=[0]*3
    expected=[F(0),F(0),F(0)]
    mobile=[False]*4
    for shape,(n,e,h,t) in observed.items():
        ne=n-e
        means,changes=refs[shape]
        denominators[0]+=n
        denominators[1]+=ne
        hits[0]+=h
        hits[1]+=t
        hits[2]+=e
        for i in range(2):
            if ne:
                expected[i]+=ne*means[i]
        expected[2]+=n*means[3]
        for i,variable in enumerate(changes):
            mobile[i]|=variable and (n if i==3 else ne)>0
    return [1,*denominators,*hits,*(round(GRID*x) for x in expected),*map(int,mobile)]


def placement(rows,canonical,form,audit,budget):
    triples=list(neighbor.centers(rows))
    marks={x[1] for tr in triples for x in tr}
    middles={tr[1][1] for tr in triples}
    data={line:line_shapes(words,canonical,form,audit) for _,line,words in rows if line in marks}
    groups=defaultdict(list)
    classes={}
    for _,line,words in rows:
        if line in marks:
            key=classes[line]=(len(words)-1,line in middles)
            groups[key].append(line)
    opportunities=[set(),set()]
    for a,b,c in ([r[1] for r in tr] for tr in triples):
        opportunities[0].update((tuple(sorted((a,b))),tuple(sorted((b,c)))))
        opportunities[1].add(tuple(sorted((a,c))))
    tables={}
    refs={}
    bands=[]
    for pairs in opportunities:
        total=[0]*13
        for a,b in sorted(pairs):
            budget()
            cell=tuple(sorted((classes[a],classes[b])))
            if cell not in refs:
                x,y=(groups[k] for k in cell)
                pool=combinations(x,2) if cell[0]==cell[1] else product(x,y)
                keys=[tuple(sorted(p)) for p in pool]
                assert len(keys)==len(set(keys)) and (a,b) in keys
                for u,v in keys:
                    if (u,v) not in tables:
                        tables[u,v]=match_counts(data[u],data[v],audit)
                refs[cell]=reference(tables[k] for k in keys)
            observed=tables[a,b]
            if observed:
                record=pair_record(observed,refs[cell])
                total=[x+y for x,y in zip(total,record,strict=True)]
        bands.append(total)
    proof=sha256(encode([(k,sorted(v.items())) for k,v in sorted(tables.items())])).hexdigest()
    assert not opportunities[0]&opportunities[1]
    return dict(triples=len(triples),roster=[len(x) for x in opportunities],bands=bands,proof=proof)


def score(band,axis):
    n=band[1 if axis==3 else 2]
    if axis==2:
        observed,expect=band[3]-band[4],band[6]-band[7]
    else:
        i=2 if axis==3 else axis
        observed,expect=band[3+i],band[6+i]
    return F(GRID*observed-expect,GRID*n)


def summarize(book,label,audit,seed):
    groups={}
    for group,rows in book.items():
        b=[p["maps"][label]["bands"] for p in rows.values()]
        groups[group]=[[sum(z[band][j] for z in b) for j in range(13)] for band in range(2)]
    results={}
    for axis,name in enumerate(MODES):
        denom=1 if axis==3 else 2
        roster={g:b for g,b in groups.items() if min(x[denom] for x in b)>0}
        support=dict(groups=len(roster),line_pairs=[sum(q[d][0] for q in roster.values()) for d in range(2)],
                     matched_opportunities=[sum(q[d][denom] for q in roster.values()) for d in range(2)],
                     mobile=[sum(q[d][9+axis] for q in roster.values()) for d in range(2)],
                     mobile_groups=[sum(q[d][9+axis]>0 for q in roster.values()) for d in range(2)])
        passes=(support["groups"]>=10 and min(support["line_pairs"])>=30 and
                min(support["mobile"])>=25 and min(support["mobile_groups"])>=10)
        t=results[name]=dict(support=support|dict(passes=passes),status="UNASSESSABLE")
        if roster:
            t["residual_means"]=[float(sum(score(q[d],axis) for q in roster.values())/len(roster))
                                  for d in range(2)]
        if passes:
            points={}
            for g,b in roster.items():
                estimate=score(b[0],axis)-score(b[1],axis)
                error=sum(F(q[0]*(2 if axis==2 else 1),2*GRID*q[denom]) for q in b)
                points[g]=[estimate-error,estimate+error]
            effect=inventory.roles.statistic(points,seed+axis,audit,MARGIN)
            t.update(effect=effect,status=inventory.replacement.decision(effect))
    return results


def verdict(panels):
    h,e,d=([p[k]["status"] for p in panels] for k in MODES[:3])
    if h==e==["POSITIVE"]*4:
        return "SHARED_LOCALITY"
    if h==["POSITIVE"]*4 and d==["POSITIVE"]*4:
        return "BEGINNING_LOCALITY"
    if e==["POSITIVE"]*4 and d==["NEGATIVE"]*4:
        return "ENDING_LOCALITY"
    if h==e==["EQUIVALENT"]*4:
        return "EDGE_LOCALITY_EQUIVALENT"
    return "UNASSESSABLE" if "UNASSESSABLE" in h+e+d else "OPEN"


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
        forms=({w:tuple(w) for w in canonical},canonical)
        ledger={}
        for g,book in sorted(groups.items()):
            ledger[g]={}
            for p,rows in sorted(book.items()):
                rows=sorted(rows)
                assert len({r[0] for r in rows})==len(rows)
                ledger[g][p]=dict(maps={m:placement(rows,canonical,form,audit,budget)
                                         for m,form in zip(MAPS,forms,strict=True)},
                                  original_lines=len(rows),original_words=sum(len(r[2]) for r in rows))
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(book)))
            budget()
        panels={m:summarize(ledger,m,audit,2074000+100*vi+25*i) for i,m in enumerate(MAPS)}
        views[v]=dict(panels=panels,ledger=ledger,strict_lines=len(entries[v]),strict_words=n)
    return dict(outcome=verdict([p for z in views.values() for p in z["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    for audit in (False,True):
        ws=lambda w: tuple(w)
        a,b=("abcde","fbcde","abcgh"),("abcde","kbcde","abcfg")
        canonical={w:ws(w) for w in (*a,*b)}
        x,y=(line_shapes(("unused",*row),canonical,canonical,audit) for row in (a,b))
        found=match_counts(x,y,audit)
        assert sorted(found.values())==[[1,0,0,1],[4,1,3,0]]
        direct=reference([found])
        assert pair_record(found,direct)==[1,5,4,3,1,1,3*GRID,GRID,GRID,0,0,0,0]

    a,b,c,d=((tuple([w]),tuple(w)) for w in ("abcde","fbcde","fxyde","fxyyz"))
    unit={w:u for (w,),u in (a,b,c,d)}
    rows=[(i,f"f2r.{i}",["unused",row[0],row[0]]) for i,(row,_) in enumerate((a,b,c,d),1)]
    flat={q:placement(rows,unit,unit,q,lambda:None) for q in (False,True)}
    assert flat[False]==flat[True] and flat[False]["roster"]==[3,2]
    near,far=flat[False]["bands"]
    assert near[1]==6 and far[1]==4 and near[3]>far[3]
    assert far[3]==0 and near[9]>0 and far[10]>0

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
        table={c:"A"+"123456789abcdefghijklmnopq"[i] for i,c in enumerate("abcdefghijklmnopqrstuvwxyz")}
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in invented.fixture():
                rank=int(r["locus_id"].rsplit(".",1)[1])
                block="abcdefghi"[(rank-1)//3%9]
                a,b,c=(chr(ord("a")+i) for i in ((rank-1)%23,rank%23,(rank+1)%23))
                tokens=["unused",a+"bgd"+block,b+"bgd"+block,"lmx"+block+a,
                        "lmx"+block+b,c+"tsm"+block,"tsm"+block+c]
                units=[[table[c] for c in w] for w in tokens]
                spans=[[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(w)] for w in units]
                f.write(encode(r|dict(tokens=tokens,units=units,spans=spans,
                                    source_line_start=rank,source_line_end=rank)))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["panels"][m]["BEGINNING_ENDING"]["support"]["passes"]
                   for v in result["views"].values() for m in MAPS)
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["separate exact, beginning, ending and nonexact opportunity counts",
                "immobile strata and known localized contacts with contiguous source triples",
                "two complete invented fit-free normal paths with exact audit"]))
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
