"""Compare matched flanking donor stocks at the same required line introductions."""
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
from tools import E2034 as inventory, E2053 as packing, E2037 as invented, E2058 as urn, E2067 as seeds

base, page, encode = inventory.base, inventory.page, inventory.encode
bridge, markers = inventory.bridge, inventory.markers
SOURCE, VIEWS, MAPS = inventory.SOURCE, inventory.VIEWS, inventory.MAPS
OUT = "results/E2068"
REG = "data/metadata/E2068_registration.json"
PROTOCOL = "experiments/E2068_MATCHED_NEIGHBOR_ROOTS_PROTOCOL.md"
CODE = "tools/E2068.py"
HARD_SECONDS = 240
MODES = ("EDIT_BEYOND_EXACT","EXACT","ALL")
GRID = 10**12
BOUND_BYTES = 8*1024**2
MARGIN = F(1,50)


def cells(words,widths):
    book=defaultdict(set)
    for j,w in enumerate(words):
        role=0 if j==0 else 2 if j==len(words)-1 else 1
        book[role,*widths[w]].add(w)
    return book


def centers(rows):
    for previous,target,following in zip(rows,rows[1:],rows[2:]):
        suffix=[x[1].rsplit(".",1)[1] for x in (previous,target,following)]
        if all(s.isascii() and s.isdecimal() for s in suffix):
            a,b,c=map(int,suffix)
            if a+1==b and b+1==c:
                yield previous,target,following


def line_roots(words,neighbors,audit):
    if audit:
        order=list(dict.fromkeys(words))
        edges=[(i,j) for i,j in combinations(range(len(order)),2) if order[j] in neighbors[order[i]]]
        return [order[j] for j in seeds.seed_roots([0]*len(order),edges,set(),True)[-1]]
    earlier=set()
    roots=[]
    for w in words:
        if w not in earlier and not (neighbors[w]&earlier):
            roots.append(w)
        earlier.add(w)
    return roots


def anchor_probability(word, neighbors, stock, size, audit):
    false_exact=F(1)
    false_all=F(1)
    for key,k in sorted(size.items()):
        group=stock[key]
        exact=int(word in group)
        combined=exact+len(group&neighbors[word])
        assert 0<=exact<=combined<=len(group)
        false_exact*=urn.absent(len(group),exact,k,audit)
        false_all*=urn.absent(len(group),combined,k,audit)
    return 1-false_exact,1-false_all


def compare(word,neighbors,previous,later,size,audit):
    p,a=anchor_probability(word,neighbors,previous,size,audit)
    q,b=anchor_probability(word,neighbors,later,size,audit)
    assert 0<=p<=a<=1 and 0<=q<=b<=1
    r=((a-p)-(b-q),p-q,a-b)
    responsive=sum((1<<i) for i,x in enumerate(r) if x)
    return [round(GRID*x) for x in (p,a,q,b)],responsive


def group_record(book,widths,neighbors,audit,budget):
    counts=Counter()
    records={m:[] for m in MAPS}
    for literal,rows in sorted(book.items()):
        ordered=sorted(rows)
        assert len(ordered)==len({i[0] for i in ordered})
        counts["eligible_lines"]+=len(ordered)
        counts["possible_neighbor_triples"]+=max(0,len(ordered)-2)
        for lo,center,hi in centers(ordered):
            counts["numeric_triples"]+=1
            p=cells(lo[2],widths)
            q=cells(hi[2],widths)
            size={k:min(len(p[k]),len(q[k])) for k in p.keys()&q.keys()}
            if not size:
                counts["empty_match"]+=1
                continue
            counts["matched_triples"]+=1
            counts["matched_donor_types_per_arm"]+=sum(size.values())
            for m,side in zip(MAPS,neighbors,strict=True):
                for word in line_roots(center[2],side,audit):
                    values,changed=compare(word,side,p,q,size,audit)
                    ident=sha256(encode([literal,center[1],word])).hexdigest()
                    records[m].append([ident,values,changed])
            budget()
    return dict(counts=dict(counts),maps=records)


def deltas(values):
    p,a,q,b=values
    return [(a-p)-(b-q),p-q,a-b]


def assessment(ledger,m,audit,seed):
    book={g:r["maps"][m] for g,r in ledger.items() if r["maps"][m]}
    count=sum(map(len,book.values()))
    support=dict(roots=count,groups=len(book))
    tests={}
    for i,name in enumerate(MODES):
        changed={g:sum(bool(r[2]&(1<<i)) for r in rows) for g,rows in book.items()}
        total=sum(changed.values())
        n=sum(z>0 for z in changed.values())
        passes=count>=100 and len(book)>=15 and total>=40 and n>=12
        test=tests[name]=dict(status="UNASSESSABLE",
                             support=support|dict(changed=total,changed_groups=n,passes=passes))
        if passes:
            error=F(2 if i==0 else 1,GRID)
            points={}
            for g,rows in book.items():
                point=F(sum(deltas(r[1])[i] for r in rows),GRID*len(rows))
                points[g]=[point-error,point+error]
            effect=inventory.roles.statistic(points,seed+i,audit,MARGIN)
            test.update(effect=effect,status=inventory.replacement.decision(effect))
    rate=[]
    if book:
        for j in range(4):
            rate.append(float(sum(F(sum(r[1][j] for r in rows),GRID*len(rows))
                                  for rows in book.values())/len(book)))
    return dict(tests=tests,coverage_slots=support,mean_anchor_probabilities=rate)


def verdict(panels):
    states=[p["tests"]["EDIT_BEYOND_EXACT"]["status"] for p in panels]
    if all(s=="POSITIVE" for s in states):
        return "EARLIER_EDIT_ADVANTAGE"
    if all(s=="NEGATIVE" for s in states):
        return "LATER_EDIT_ADVANTAGE"
    if all(s=="EQUIVALENT" for s in states):
        return "EDIT_DIRECTION_EQUIVALENT"
    return "UNASSESSABLE" if "UNASSESSABLE" in states else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        groups=defaultdict(lambda:defaultdict(list))
        nwords=0
        for loc,row in sorted(entries[v].items()):
            words=row["tokens"]
            nwords+=len(words)
            bridge.remember(zip(words,row["units"],strict=True),canonical,inverse)
            groups[row["group"]][row["page"]].append((row["role"]["source_line_start"],loc,words))
        if not owned:
            assert (len(entries[v]),nwords)==((682,5682),(1575,14251))[vi]
        widths={w:(len(w),len(u)) for w,u in canonical.items()}
        forms=({w:tuple(w) for w in canonical},canonical)
        neighbors=[]
        graph_binding=[]
        for m,form in zip(MAPS,forms,strict=True):
            graph=seeds.GRAPH.edges(form,audit,budget)
            side={w:set() for w in form}
            for a,b in graph:
                assert form[a]!=form[b]
                side[a].add(b)
                side[b].add(a)
            neighbors.append(side)
            graph_binding.append([m,len(form),len(graph),sha256(encode(sorted(graph))).hexdigest()])
        ledger={}
        for g,book in sorted(groups.items()):
            row=ledger[g]=group_record(book,widths,neighbors,audit,budget)
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,counts=row["counts"]))
        support=dict(sum((Counter(r["counts"]) for r in ledger.values()),Counter()))
        assert support["eligible_lines"]==len(entries[v])
        panels={m:assessment(ledger,m,audit,2068000+100*vi+10*i) for i,m in enumerate(MAPS)}
        assert all(x["coverage_slots"]["roots"]<=nwords for x in panels.values())
        views[v]=dict(panels=panels,ledger=ledger,strict_lines=len(entries[v]),strict_words=nwords,
                      support=support,graph_binding=graph_binding)
    return dict(outcome=verdict([p for z in views.values() for p in z["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    side={"aaa":{"aab","aba"},"aab":{"aaa"},"aba":{"aaa"},"xyz":set()}
    assert line_roots(["aab","aba","aaa","xyz","aab"],side,True)==[
        "aab","aba","xyz"]==line_roots(["aab","aba","aaa","xyz","aab"],side,False)
    first={(1,3,3):{"aaa","aab","xyz"}}
    second={(1,3,3):{"aba","xyz"}}
    counts={(1,3,3):1}
    base=compare("aaa",side,first,second,counts,False)
    assert base==compare("aaa",side,first,second,counts,True)
    assert base==([333333333333,666666666667,0,500000000000],7)
    assert compare("aaa",side,first,first,counts,True)[1]==0
    assert not list(centers([(0,"f1r.1",[]),(1,"f1r.2",[]),(2,"f1r.5",[])]))
    assert len(list(centers([(0,"f1r.1",[]),(1,"f1r.2",[]),(2,"f1r.3",[])])))==1
    full=[["f"*64,[GRID]*4,7]]*(2*seeds.WORDS_BOUND)
    assert len(encode(full))<BOUND_BYTES*3//4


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
        assert len(encode(result)) < BOUND_BYTES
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
                if rank>3:
                    continue
                triplet=(("zzz","abx","fox","yuy","pqq","bbb","zzu"),
                         ("zzw","aby","foz","yuz","rqq","bbc","zzx"),
                         ("aaa","ddd","ggg","hhh","iii","jjj","lll"))
                for i,word in enumerate(triplet[rank-1]):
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
        assert result["outcome"]=="EARLIER_EDIT_ADVANTAGE"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["same-line ordered roots under direct and graph-search algorithms",
                "exact donor and one-edit difference with matched shape stock, full output budget",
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
