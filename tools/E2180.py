"""Separate familiar-set mass and within-set prediction of a replacement sign."""
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum,log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2178 as sign

floor,site,allocation=sign.floor,sign.context,sign.allocation
SOURCE,VIEWS,HARD_SECONDS=floor.SOURCE,floor.VIEWS,floor.HARD_SECONDS
base,page,encode,markers=floor.base,floor.page,floor.encode,floor.markers
OUT="results/E2180"
REG="data/metadata/E2180_registration.json"
PROTOCOL="experiments/E2180_FAMILIAR_REPLACEMENT_CHOICES_PROTOCOL.md"
CODE="tools/E2180.py"
COMPARISONS=(("LEXICAL_OVER_POSITION",1,0),("TYPED_OVER_LEXICAL",2,1),
             ("GROUPED_OVER_LEXICAL",3,1),("GROUPED_OVER_TYPED",3,2),
             ("TYPED_OVER_POSITION",2,0),("GROUPED_OVER_POSITION",3,0))
PANELS=("KNOWN_MULTIPLE","KNOWN_ALL","WITHIN_LINE")
LIMITS={"KNOWN_MULTIPLE":(30,15),"KNOWN_ALL":(50,16),"WITHIN_LINE":(18,9)}
MARGIN=sign.MARGIN


def projections(raw,seen,actual,lexical):
    """Disintegrate the original full candidate laws into membership and within-set mass."""
    full=[sign.normalized(r) for r in raw]
    mass=[fsum(p[i] for i in seen) for p in full]
    full_bits=[log2(q[actual]) for q in full]
    if actual not in seen:
        return full_bits,mass,None
    idx=seen.index(actual)
    reduced=[[r[i] for i in seen] for r in raw]
    logs=[reduced[0],[log2(x+.5) for x in lexical],*reduced[1:]]
    bits=[log2(sign.normalized(r)[idx]) for r in logs]
    for conditioned,j in zip((bits[0],bits[2],bits[3]),range(3),strict=True):
        assert abs(full_bits[j]-log2(mass[j])-conditioned)<1e-10
    return full_bits,mass,dict(target_index=idx,logs=logs,word_bits=bits)


def fit(rows,audit,budget):
    q,novel,info=allocation.fitted_laws(rows,floor.joint.CAP,audit,budget)
    assert allocation.MODELS[1:3]==("GROUP2","TYPED2")
    stock={r["word"] for r in rows}
    pos,position_proof=sign.role_frequencies(rows,audit)
    lexical=Counter((r["role"],r["word"]) for r in rows)
    alphabet=tuple(sorted(floor.grouped.ALPHABET))

    @lru_cache(maxsize=4000)
    def table(anchor,role,i):
        forms=site.site_words(anchor,i,alphabet,audit)
        count=pos.get((role,len(anchor),i),Counter())
        b=[q(w,role)[0] for w in forms]
        raw=[[log2(count[w[i]]+.5) for w in forms],[x[2] for x in b],[x[1] for x in b]]
        known=[j for j,w in enumerate(forms) if w in stock]
        l=[lexical[role,forms[j]] for j in known]
        budget()
        return forms,raw,known,l

    def score(anchor,target,role,i):
        forms,raw,known,l=table(anchor,role,i)
        index=forms.index(target)
        f,m,c=projections(raw,known,index,l)
        assert (c is not None)==(target in stock)
        return dict(width=len(anchor),site=i,full_bits=f,known_mass=m,
                    known_target=c is not None,fitting_seen_alternatives=len(known),
                    legal_candidates=len(forms),known_choice=c,lexical_counts=l,
                    full_candidate_sha256=sha256(encode(forms)).hexdigest(),
                    known_candidate_sha256=sha256(encode([forms[n] for n in known])).hexdigest())
    proof=dict(position=position_proof,inventory_sha256=info["grouped_fit"]["inventory_hash"],
               stock_sha256=sha256(encode(sorted(stock))).hexdigest(),
               lexical_sha256=sha256(encode(sorted(lexical.items()))).hexdigest(),novelty=novel)
    return score,proof


def select(row,panel):
    if not row["known_target"]:
        return False
    if panel=="KNOWN_ALL":
        return True
    if row["fitting_seen_alternatives"]<2:
        return False
    return panel=="KNOWN_MULTIPLE" or row["within_line"]


def assess(book,panel,seed,audit):
    selected={g:[r for p in pp.values() for r in p["rows"] if select(r,panel)]
              for g,pp in book.items()}
    groups={g:rr for g,rr in selected.items() if rr}
    slots=sum(map(len,groups.values()))
    supported=slots>=LIMITS[panel][0] and len(groups)>=LIMITS[panel][1]
    comparisons={}
    for j,(label,a,b) in enumerate(COMPARISONS):
        values={g:fsum(r["known_choice"]["word_bits"][a]-r["known_choice"]["word_bits"][b] for r in rr)/len(rr)
                for g,rr in groups.items()}
        comparisons[label]=floor.memory.infer(values,seed+j,audit,MARGIN) if supported else dict(status="UNASSESSABLE")
    split={}
    for j,label in enumerate(("TYPED","GROUPED"),1):
        readings={}
        for g,rr in groups.items():
            full=fsum(r["full_bits"][j]-r["full_bits"][0] for r in rr)/len(rr)
            membership=fsum(log2(r["known_mass"][j])-log2(r["known_mass"][0]) for r in rr)/len(rr)
            within=fsum(r["known_choice"]["word_bits"][j+1]-r["known_choice"]["word_bits"][0] for r in rr)/len(rr)
            assert abs(full-membership-within)<1e-10
            readings[g]=(full,membership,within)
        by_key={name:fsum(x[k] for x in readings.values())/len(readings) if readings else None
                for k,name in enumerate(("full","membership","within"))}
        split[label]=by_key
    return dict(support=dict(slots=slots,groups=len(groups),passes=supported),comparisons=comparisons,
                decomposition=split)


def replay(book):
    groups={g:[r for p in pages.values() for r in p["rows"]] for g,pages in book.items()}
    groups={g:rr for g,rr in groups.items() if rr}
    return [fsum(fsum(r["full_bits"][j]-r["full_bits"][0] for r in rr)/len(rr) for rr in groups.values())/len(groups)
            for j in (1,2)]


def verdict(views):
    cards=[v["panels"]["KNOWN_MULTIPLE"] for v in views.values()]
    if any(not p["support"]["passes"] for p in cards):
        return "UNASSESSABLE_KNOWN_MULTIPLE"
    scores=[[p["comparisons"][k]["status"] for p in cards]
            for k in ("TYPED_OVER_LEXICAL","GROUPED_OVER_LEXICAL")]
    wins=[k==["POSITIVE","POSITIVE"] for k in scores]
    if all(wins):
        return "BOTH_CONTEXT_LAWS_GAIN_BEYOND_FREQUENCY"
    if wins[0]:
        return "TYPED_GAIN_BEYOND_FREQUENCY"
    if wins[1]:
        return "GROUPED_GAIN_BEYOND_FREQUENCY"
    if scores==[["NEGATIVE"]*2]*2:
        return "WORD_FREQUENCY_BEATS_CONTEXT"
    if scores==[["EQUIVALENT"]*2]*2:
        return "WORD_FREQUENCY_EQUIVALENT"
    return "OPEN_OR_MIXED"

def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    assert floor.grouped.prior.whole.prior.prefix.role.__module__=="tools.E1711"
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    original=floor.grouped.input_rows(raw,entries,audit,budget)
    views={}
    for i,v in enumerate(VIEWS):
        rows=original[v]
        assert len(rows)==(5000,12676)[i]
        groups=defaultdict(lambda:defaultdict(list))
        for r in rows:
            groups[r["group"]][r["page"]].append(r)
        book,fits={},{}
        for f in range(5):
            reserve=(f+1)%5
            train_groups={g for g in groups if folds[g] not in (f,reserve)}
            reserved={g for g in groups if folds[g]==reserve}
            held={g for g in groups if folds[g]==f}
            assert train_groups and reserved and held
            train=[r for r in rows if r["group"] in train_groups]
            score,proof=fit(train,audit,budget)
            fits[str(f)]=dict(train=sorted(train_groups),reserved=sorted(reserved),held=sorted(held),
                              train_words=len(train),proof=proof)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=f,groups=len(train_groups)))
            for g in sorted(held):
                book[g]={p:site.page_record(rs,score,audit,budget) for p,rs in sorted(groups[g].items())}
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(groups[g])))
        assert set(book)==set(groups)
        count=Counter()
        for material in book.values():
            for p in material.values():
                count.update(p["counts"])
        if not owned:
            assert tuple(count[k] for k in ("windows","returns","exact","distinct"))==(
                ((4514,315,44,64),(12121,936,129,170))[i])
        panels={k:assess(book,k,2180000+1000*i+100*j,audit) for j,k in enumerate(PANELS)}
        if not owned:
            selected=panels["KNOWN_MULTIPLE"]["support"]
            assert (selected["slots"],selected["groups"])==((35,17),(114,27))[i]
        views[v]=dict(words=len(rows),counts=dict(count),fits=fits,ledger=book,panels=panels,
                      full_position_replay=replay(book))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        if peak >= 768*1024**2 or time.monotonic()-start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row))
                stream.flush()
                assert stream.tell()<1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path,digest,True)
            result = evaluate(raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def qualify():
    raw=[[log2(p) for p in rr] for rr in ([.25]*4,[.1,.2,.6,.1],[.2,.2,.4,.2])]
    f,m,c=projections(raw,[0,2],2,[4,1])
    assert abs(m[0]-.5)<1e-12 and abs(m[1]-.7)<1e-12
    assert abs(2**c["word_bits"][1]-.25)<1e-12
    assert abs(2**c["word_bits"][2]-6/7)<1e-12
    assert projections(raw,[0,2],1,[4,1])[2] is None
    assert projections(raw,[],1,[])[1]==[0.,0.,0.]
    assert [ROLE for ROLE in (floor.grouped.prior.whole.prior.prefix.role(i,5) for i in range(1,5))]==[
        "SECOND","INTERIOR","INTERIOR","LAST"]


def fixture():
    role=floor.grouped.prior.whole.prior.prefix.role
    mapping=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    cursors=Counter()
    words=("aibd","fghjk","aicd","fghjk","aied","fghjk")
    for row,split,folds in site.fixture():
        tokens,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        p=row["locus_id"].rsplit(".",1)[0]
        for i in range(1,len(tokens)):
            k=row["source"],p,role(i,len(tokens))
            t=words[cursors[k]%len(words)]
            cursors[k]+=1
            raw=[mapping[c] for c in t]
            tokens[i],units[i]=t,raw
            spans[i]=[dict(start=n,end=n+1,code=u,rule_line=1) for n,u in enumerate(raw)]
        yield row | dict(tokens=tokens,units=units,spans=spans),split,folds


def owned():
    folder=OUT+"/owned/"+str(time.time_ns())
    base.write(folder+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        qualify()
        path=folder+"/invented.jsonl.gz"
        with gzip.open(ROOT/path,"xb") as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        digest=base.sha(path)
        run_once(path,digest,split,folds,folder,False,"0"*40,True)
        floor.verify_producer_receipt(folder,"0"*40,path)
        receipt=run_once(path,digest,split,folds,folder,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        z=base.readgz(folder+"/producer.json.gz")
        assert all(v["panels"]["KNOWN_MULTIPLE"]["support"]["passes"] for v in z["views"].values())
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,checks=[
        "known and unfamiliar outcome finite decomposition",
        "unchanged original causal geometry at fixed known word candidates",
        "complete invented paired off-fold frequency and context predictions"]))
    print(folder+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    path,digest=next(iter(SOURCE.items()))
    if audit:
        floor.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
