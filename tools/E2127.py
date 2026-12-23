"""Test minimum fragment covers before and after documented same-width expansion."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2099 as historical

base,page,encode=historical.base,historical.page,historical.encode
intervention,memory=historical.intervention,historical.memory
SOURCE,MARGIN=historical.SOURCE,historical.MARGIN
HARD_SECONDS=240
OUT="results/E2127"
REG="data/metadata/E2127_registration.json"
PROTOCOL="experiments/E2127_HISTORICAL_FRAGMENT_COVER_PROTOCOL.md"
CODE="tools/E2127.py"
PANELS={"EDITED_TAILS":(200,25),"UNCHANGED_TAILS":(200,25)}


def native_lines(raw, audit, checkpoint, owned):
    rosters, inventories, census, unassigned = historical.intake(raw,audit,checkpoint,owned)
    identity, annotated = {}, {}
    placed = {ident for rows in rosters.values() for _,ident,_,_,_ in rows}
    for line in raw.splitlines():
        row=json.loads(line)
        ident=row["record_id"]
        if ident not in placed:
            continue
        assert row["status"]=="accepted" and row["page_event_path"] and row["line_event_path"]
        assert ident not in identity
        identity[ident]=(row["byte_start"],row["page_event_path"],row["line_event_path"])
        if row["class"]=="marked_changed":
            parts=[]
            for source in row["spans"]:
                a,b=(source[k]["text"] for k in ("facs","dipl"))
                if a!=b:
                    assert a and b
                    parts.append((a,b))
            assert parts
            annotated[ident]=parts
    assert set(identity)==placed
    corpus={}
    for page_id,rows in rosters.items():
        events=defaultdict(list)
        for offset,ident,role,written,expanded in rows:
            actual,page,which=identity[ident]
            assert offset==actual and page==page_id
            events[which].append((ident,role,written,expanded))
        assert len(events)==inventories[page_id]["counts"].get("admitted_lines",0)
        assert sum(map(len,events.values()))==len(rows)
        for words in events.values():
            assert len(words)>=3 and words[0][1]=="SECOND" and words[-1][1]=="LAST"
        corpus[page_id]=events
    return corpus,annotated,inventories,census,unassigned


def fragment_map(fragments):
    heads=defaultdict(list)
    for fragment in sorted(fragments):
        assert len(fragment)>=2
        heads[fragment[0]].append(fragment)
    return heads


def cover(tape,dictionary,audit):
    # Every literal code point, including a previously unseen one, has singleton support.
    n=len(tape)
    if audit:
        required=[0]*(n+1)
        for i in range(n-1,-1,-1):
            options=(required[i+len(piece)] for piece in dictionary.get(tape[i],())
                     if tape.startswith(piece,i))
            required[i]=1+min((required[i+1],*options))
        return required[0]
    required=[0]+[n+1]*n
    for i,char in enumerate(tape):
        step=required[i]+1
        required[i+1]=min(required[i+1],step)
        for piece in dictionary.get(char,()):
            if tape.startswith(piece,i):
                end=i+len(piece)
                required[end]=min(required[end],step)
    return required[-1]


def fit(corpus,annotated,train,budget):
    parts=set()
    source_words=0
    for name in train:
        for words in corpus[name].values():
            for ident,role,_,_ in words:
                if role!="INTERIOR" or ident not in annotated:
                    continue
                source_words+=1
                parts.update(piece for pair in annotated[ident] for piece in pair if len(piece)>=2)
        budget()
    return fragment_map(parts), dict(fitting_marked_words=source_words,
          fragment_types=len(parts),width_histogram=dict(Counter(str(len(x)) for x in parts)),
          fragment_sha256=sha256(encode(sorted(parts))).hexdigest())


def line_result(words,dictionary,audit):
    tape="".join(words)
    minimum=cover(tape,dictionary,audit)
    forced=sum(cover(w,dictionary,audit) for w in words)
    assert 0<minimum<=forced<=len(tape)
    return forced-minimum,len(tape)-minimum


def measure(events,dictionary,audit,budget):
    book={p:Counter() for p in PANELS}
    by_code=sha256()
    for line,rows in sorted(events.items()):
        budget()
        before=tuple(r[2] for r in rows)
        after=tuple(r[3] for r in rows)
        widths=list(map(len,before))
        assert widths==list(map(len,after))
        x,saved_old=line_result(before,dictionary,audit)
        y,saved_new=line_result(after,dictionary,audit)
        edited=sum(a!=b for a,b in zip(before,after,strict=True))
        assert edited or (x,y,saved_old,saved_new)==(y,x,saved_new,saved_old)
        panel="EDITED_TAILS" if edited else "UNCHANGED_TAILS"
        book[panel].update(n=1,words=len(rows),signs=sum(widths),changed_words=edited,
            written_incompatible=int(x>0),expanded_incompatible=int(y>0),
            written_extra=x,expanded_extra=y,written_saved=saved_old,expanded_saved=saved_new,
            changed_to_incompatible=int(x==0 and y>0),changed_to_compatible=int(x>0 and y==0),
            both_incompatible=int(x>0 and y>0))
        by_code.update(encode([line,[r[0] for r in rows],widths,edited,x,y,saved_old,saved_new]))
    names=("n","words","signs","changed_words","written_incompatible","expanded_incompatible",
           "written_extra","expanded_extra","written_saved","expanded_saved","changed_to_incompatible",
           "changed_to_compatible","both_incompatible")
    assert sum(x["n"] for x in book.values())==len(events)
    return dict(panels={p:{key:d[key] for key in names} for p,d in book.items()},
                identity_sha256=by_code.hexdigest())


def assess(book,panel,seed,audit):
    rows={name:r["panels"][panel] for name,r in book.items() if r["panels"][panel]["n"]}
    totals=Counter()
    for row in rows.values():
        totals.update(row)
    n,pages=totals["n"],len(rows)
    mn,mp=PANELS[panel]
    passed=n>=mn and pages>=mp
    values={name:(r["expanded_incompatible"]-r["written_incompatible"])/r["n"] for name,r in rows.items()}
    test=memory.infer(values,seed,audit,MARGIN) if passed else dict(status="UNASSESSABLE")
    return dict(support=dict(lines=n,page_events=pages,passes=passed),counts=dict(totals),test=test)


def evaluate(raw,audit,budget,checkpoint,owned):
    corpus,annotated,inventories,census,unassigned=native_lines(raw,audit,checkpoint,owned)
    eligible={name for name,events in corpus.items() if events}
    order=sorted(eligible,key=lambda p:(sha256(encode(p)).hexdigest(),p))
    folds=[order[i::5] for i in range(5)]
    assert all(folds)
    book,receipts={},{}
    for i,held in enumerate(folds):
        train=sorted(eligible-set(held))
        assert not set(held)&set(train)
        dictionary,evidence=fit(corpus,annotated,train,budget)
        receipts[str(i)]=dict(train=train,held=sorted(held),fit=evidence)
        checkpoint(dict(stage="FIT_SEALED",fold=i,fragments=evidence["fragment_types"]))
        for p in sorted(held):
            book[p]=measure(corpus[p],dictionary,audit,budget)
            checkpoint(dict(stage="PAGE_COMPLETE",page=p,n=book[p]["panels"]["EDITED_TAILS"]["n"]))
    assert set(book)==eligible
    panels={p:assess(book,p,2127000+100*i,audit) for i,p in enumerate(PANELS)}
    primary=panels["EDITED_TAILS"]
    active = all(r["fit"]["fragment_types"]>0 for r in receipts.values())
    outcome=primary["test"]["status"] if active else "UNASSESSABLE_FRAGMENT_SUPPORT"
    if not owned:
        assert sum(p["counts"]["n"] for p in panels.values())==1689
        assert primary["counts"]["changed_words"]==2575
    return dict(outcome=outcome,panels=panels,ledger=book,fits=receipts,census=census,
                page_inventories=inventories,unassigned=unassigned,protected_access=False)


def qualify():
    groups=fragment_map({"ab","bc","qe"})
    for audit in (False,True):
        assert line_result(("cc","ax","east"),groups,audit)==(0,0)
        assert line_result(("cc","aq","east"),groups,audit)==(1,1)
        assert line_result(("a","b","c"),groups,audit)==(1,1)
        assert line_result(("ab","c"),groups,audit)==(0,1)
        assert cover("aΩxee",groups,audit)==5
        assert cover("a e",groups,audit)==3
        assert assess({},"EDITED_TAILS",2127000,audit)["test"]["status"]=="UNASSESSABLE"


def fixture():
    plain,marked=intervention.previous.plain,intervention.known.prior.example
    index=0
    for p in range(124):
        title=f"owned-{p:03d}"
        for l in range(70):
            line=f"line-{l:02d}"
            for w in ("primus","moran"):
                yield plain(title,line,index,w)
                index+=1
            if l%2==0:
                yield marked(title,line,index,["aba",""],[("x","q")])
            else:
                yield plain(title,line,index,"ababyeh")
            index+=1
            for w in ("east","cabaaa","tractum"):
                yield plain(title,line,index,w)
                index+=1
            yield marked(title,line,index,["ab","d"],[("c","qe")])
            index+=1
            yield plain(title,line,index,"finis")
            index+=1
            if l in (3,4):
                yield plain(title,line,index,"optional") | dict(status="excluded",reason="owned line exclusion")
                index+=1


def verify_producer_receipt(out,freeze,expected):
    receipt=base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"]==freeze and receipt["status"]=="COMPLETE"
    assert receipt["sources_consumed"]==[expected]
    payload=f"{out}/producer.json.gz"
    assert receipt["outputs"]=={payload:base.sha(payload)}
    assert not (ROOT/out/"producer_original_failure.json").exists()


def run_once(path, digest, out, audit, freeze, owned=False):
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
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E013_PAIRED_ONLY"))
            consumed.append(path)
            raw = intervention.previous.archive.read(path,digest)
            result = evaluate(raw,audit,budget,checkpoint,owned)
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
        path=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/path,"xb") as f:
            for r in fixture():
                f.write(encode(r))
        digest=base.sha(path)
        run_once(path,digest,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,digest,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        a=base.readgz(out+"/producer.json.gz")
        assert a["panels"]["EDITED_TAILS"]["support"]["passes"] and a["outcome"]=="POSITIVE" and a["census"]["excluded"]==248
        assert a["census"]["width_changing"]==124*70
        assert len(a["ledger"])==124
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["same width inventory and exact whole-tail minimum covers",
            "planted paired change at a genuine cut and singleton support",
            "full paired archive, original lines, unchanged controls and no width-changing interventions"]))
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
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
