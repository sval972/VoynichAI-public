"""Score a single terminal production change at exact accepted substitution sites."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from math import exp2, fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2155 as parent, E1790 as historical

base,page,encode,markers = parent.base,parent.page,parent.encode,parent.markers
grouped,memory = parent.grouped,parent.memory
spelling = parent.parent.spelling
VIEWS,HARD_SECONDS = parent.VIEWS,parent.HARD_SECONDS
STRUCTURE = historical.STRUCTURE
SOURCE = spelling.SOURCE | {STRUCTURE:historical.STRUCTURE_SHA}
OUT = "results/E2156"
REG = "data/metadata/E2156_registration.json"
PROTOCOL = "experiments/E2156_SINGLE_TERMINAL_PRODUCTION_PROTOCOL.md"
CODE = "tools/E2156.py"
PANELS = ("EXACT_STOCK","ALL_STOCK")
REFERENCES = ("UNIFORM","ORDER2")
ALPHABET = tuple(sorted(grouped.ALPHABET))
flags = memory.flags


def terminal_rhs(rhs):
    return bool(rhs) and all(not token[0].isupper() for token in rhs)


def relation(before,after,rules,site):
    removed,added=before-after,after-before
    if removed.total()!=1 or added.total()!=1:
        return False
    nt,a,lo,hi = next(iter(removed))
    other,b,left,right = next(iter(added))
    return ((nt,lo,hi)==(other,left,right) and lo<=site<hi and
            terminal_rhs(rules[nt][a]) and terminal_rhs(rules[nt][b]))


def parser(rulebook,audit):
    structure=historical.grammar.SpanStructure(rulebook["rules"],rulebook["root"],audit)
    @lru_cache(maxsize=32000)
    def parse(word):
        try:
            result=structure.parse(word)
        except ValueError as error:
            if str(error)!="Ambiguous span derivation; refuse rather than choose":
                raise
            return "AMBIGUOUS",None
        if result is None:
            return "OUTSIDE",None
        return "RESOLVED",Counter({(nt,i,a,b):n for nt,i,a,b,n in result})
    return parse


def earlier_pairs(rows,audit,budget):
    current_page,current_line = None,None
    pending=[]
    past=defaultdict(dict)
    signature=defaultdict(dict)
    emitted=set()
    for k,r in enumerate(rows):
        p,l,role,w=(r[x] for x in ("page","locus","role","word"))
        if p!=current_page:
            assert current_page is None or p>current_page
            past.clear()
            signature.clear()
            emitted.clear()
            pending.clear()
            current_page,current_line=p,None
        if l!=current_line:
            for earlier in pending:
                u=earlier["word"]
                key=earlier["role"],len(u),flags(u)
                if audit:
                    past[key].setdefault(u,earlier)
                else:
                    for i in range(len(u)):
                        signature[key,i,u[:i]+u[i+1:]].setdefault(u,earlier)
            pending.clear()
            current_line=l
        if k%128==0:
            budget()
        key=role,len(w),flags(w)
        if audit:
            hits={}
            for u,earlier in past[key].items():
                indices=[i for i,(a,b) in enumerate(zip(u,w,strict=True)) if a!=b]
                if len(indices)==1:
                    hits[u]=earlier,indices[0]
        else:
            hits={u:(earlier,i) for i in range(len(w))
                  for u,earlier in signature[key,i,w[:i]+w[i+1:]].items() if u!=w}
        for u,(earlier,site) in sorted(hits.items()):
            key=role,u,w
            if key not in emitted:
                emitted.add(key)
                yield earlier,r,site
        pending.append(r)


def sample_choice(anchor,target,site,known,role,parse,rules,typed,stock):
    before=parse(anchor)[1]
    actual=parse(target)[1]
    assert before is not None and actual is not None and anchor[site]!=target[site]
    options=[]
    dispositions=Counter()
    for c in ALPHABET:
        if c==anchor[site]:
            continue
        w=anchor[:site]+c+anchor[site+1:]
        if flags(w)!=flags(anchor) or (known is not None and (w in stock)!=known):
            continue
        status,state=parse(w)
        dispositions["candidate_"+status.lower()]+=1
        if status=="RESOLVED":
            options.append((w,relation(before,state,rules,site)))
    found={w:choice for w,choice in options}
    assert target in found
    if len(set(found.values()))<2:
        return None,dispositions
    weights={w:typed(w,role)[1] for w in found}
    top=max(weights.values())
    probs={w:exp2(q-top) for w,q in weights.items()}
    favored=[w for w,v in found.items() if v]
    p=fsum(probs[w] for w in favored)/fsum(probs.values())
    assert 0.<p<1.
    answer=found[target]
    return (int(answer),len(favored)/len(found),p),dispositions


def group_record(rows,parse,rules,typed,stock,audit,budget):
    totals=Counter()
    scopes=defaultdict(Counter)
    scores=defaultdict(list)
    proof=sha256()
    for i,(a,b,site) in enumerate(earlier_pairs(rows,audit,budget)):
        u,w,role=a["word"],b["word"],b["role"]
        p,q=parse(u)[0],parse(w)[0]
        totals["pairs"]+=1
        if p=="AMBIGUOUS" or q=="AMBIGUOUS":
            totals["ambiguous"]+=1
            continue
        if p=="OUTSIDE" or q=="OUTSIDE":
            totals["outside"]+=1
            continue
        totals["resolved"]+=1
        known=w in stock
        for panel,value in zip(PANELS,(known,None),strict=True):
            row,dispositions=sample_choice(u,w,site,value,role,parse,rules,typed,stock)
            scopes[panel].update(dispositions)
            scopes[panel]["informative" if row is not None else "uniform"]+=1
            if row is not None:
                scores[panel].append(row)
        proof.update(encode([a["locus"],a["i"],b["locus"],b["i"],role,site,known]))
        if i%128==0:
            budget()
    assert totals["pairs"]==totals["ambiguous"]+totals["outside"]+totals["resolved"]
    return dict(words=len(rows),counts=dict(totals),identity_sha256=proof.hexdigest(),
        panels={k:dict(counts=dict(scopes[k]),n=len(scores[k]),actual=sum(r[0] for r in scores[k]),
                       expected=[fsum(r[i] for r in scores[k]) for i in (1,2)]) for k in PANELS})


def assess(book, panel, seed, audit):
    active={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n,g=sum(r["n"] for r in active.values()),len(active)
    ready=n>=150 and g>=20
    tests={}
    for i,key in enumerate(REFERENCES):
        res={g:(r["actual"]-r["expected"][i])/r["n"] for g,r in active.items()}
        test=memory.infer(res,seed+i,audit,.03) if ready else dict(status="UNASSESSABLE")
        tests[key]=dict(residual=test,
            observed=fsum(r["actual"]/r["n"] for r in active.values())/g if g else None,
            expected=fsum(r["expected"][i]/r["n"] for r in active.values())/g if g else None)
    return dict(support=dict(slots=n,groups=g,passes=ready),tests=tests)


def verdict(views):
    states=[m["residual"]["status"] for v in views.values() for m in v["panels"]["EXACT_STOCK"]["tests"].values()]
    if "UNASSESSABLE" in states:
        return "UNASSESSABLE"
    if all(s=="POSITIVE" for s in states):
        return "SINGLE_PRODUCTION_EXCESS"
    if all(s in ("NEGATIVE","EQUIVALENT") for s in states):
        return "NO_REGISTERED_PRODUCTION_EXCESS"
    return "OPEN_OR_MIXED"


def evaluate(raw,structure,split,folds,audit,budget,checkpoint,owned):
    rules=structure["rules"]
    assert structure["root"]=="NormalWord"
    if not owned:
        assert len(rules)==32 and sum(map(len,rules.values()))==96
    read=parser(structure,audit)
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material={v:grouped.prior.whole.project(r,audit,budget) for v,r in entries.items()}
    result={}
    for vi,v in enumerate(VIEWS):
        rows=material[v]
        assert len(rows)==(5000,12676)[vi]
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book,fits={},{}
        for fold in range(5):
            train=[r for r in rows if r["fold"]!=fold]
            held=sorted(g for g in groups if folds[g]==fold)
            other={r["group"] for r in train}
            assert held and other and not other.intersection(held)
            typed,stock,_,_=spelling.fitted_laws(train,48,audit,budget)
            fits[str(fold)]=dict(train=sorted(other),held=held,train_words=len(train),
                stock_sha256=sha256(encode(sorted(stock))).hexdigest(),stock_size=len(stock))
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            for g in held:
                book[g]=group_record(groups[g],read,rules,typed,stock,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,words=len(groups[g])))
        assert book.keys()==groups.keys()
        panels={k:assess(book,k,2156000+1000*vi+100*j,audit) for j,k in enumerate(PANELS)}
        result[v]=dict(ledger=book,panels=panels,fits=fits)
    return dict(outcome=verdict(result),views=result,source_policy_counts=policy,protected_access=False)


def owned_grammar():
    first,second=ALPHABET[:len(ALPHABET)//2],ALPHABET[len(ALPHABET)//2:]
    return dict(root="NormalWord",rules=dict(
        NormalWord=[["aa","HEAD","TAIL","aa"],["aa","OTHER","TAIL","aa"]],
        HEAD=[[c] for c in first],OTHER=[[c] for c in second],TAIL=[[c] for c in ALPHABET]))


def qualify():
    g=owned_grammar()
    x,y=g["rules"]["HEAD"][:2]
    z=g["rules"]["OTHER"][0]
    first,second,third=("aa"+c[0]+"aaa" for c in (x,y,z))
    ambiguous=dict(g,rules=g["rules"] | dict(NormalWord=g["rules"]["NormalWord"]*2))
    parts=[dict(page="p",locus="a",i=1,role="I",word=first),
           dict(page="p",locus="a",i=2,role="I",word=second),
           dict(page="p",locus="b",i=1,role="I",word=third),
           dict(page="p",locus="c",i=1,role="I",word=third)]
    for audit in (False,True):
        parse=parser(g,audit)
        before=[parse(w)[1] for w in (first,second,third)]
        assert relation(before[0],before[1],g["rules"],2)
        assert not relation(before[0],before[2],g["rules"],2)
        assert parse("xx")[0]=="OUTSIDE" and parser(ambiguous,audit)(first)[0]=="AMBIGUOUS"
        assert [(a["word"],b["word"],site) for a,b,site in earlier_pairs(parts,audit,lambda:None)]==[
            (u,third,2) for u in sorted((first,second))]
        pr=lambda w,r:(0.,-len(w),0.)
        trace,counts=sample_choice(first,second,2,True,"I",parse,g["rules"],pr,{second,third})
        assert trace==(1,.5,.5) and counts=={"candidate_resolved":2}
        assert sample_choice(first,second,2,True,"I",parse,g["rules"],pr,{second})==(
            None,{"candidate_resolved":1})
        assert not assess({},"EXACT_STOCK",2156000,audit)["support"]["passes"]


def verify_producer_receipt(out, freeze, sources):
    rec = base.load(f"{out}/producer_complete.json")
    assert rec["freeze_commit"]==freeze and rec["status"]=="COMPLETE"
    assert rec["sources_consumed"]==list(reversed(sources))
    payload = f"{out}/producer.json.gz"
    assert rec["outputs"]=={payload:base.sha(payload)}
    assert not (ROOT/out/"producer_original_failure.json").exists()


def run_once(sources, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        if peak>=768*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")
    try:
        (text_path,digest),(meta_path,meta_digest) = tuple(sources.items())
        base.write(f"{out}/{phase}_metadata_journal.json",dict(path=meta_path,sha256=meta_digest,
            role="OWNED_GRAMMAR" if owned else "AUTHORED_E1494_NORMAL_STRUCTURE"))
        consumed.append(meta_path)
        with (ROOT/meta_path).open("rb") as file:
            frame_bytes = file.read(8*1024**2)
            assert 0<len(frame_bytes)<8*1024**2
        assert sha256(frame_bytes).hexdigest()==meta_digest
        meta = json.loads(frame_bytes)
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(path=text_path,sha256=digest,
                role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(text_path)
            raw = markers.edits.read_archive(text_path,digest,True)
            result = evaluate(raw,meta,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,
            elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        path,grammar = out+"/invented.jsonl.gz",out+"/invented_structure.json"
        with gzip.open(ROOT/path,"xb") as f:
            for row,split,folds in parent.owned_records():
                f.write(encode(row))
        base.write(grammar,owned_grammar())
        sources = {p:base.sha(p) for p in (path,grammar)}
        run_once(sources,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,sources)
        receipt=run_once(sources,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        data=base.readgz(out+"/producer.json.gz")
        assert all(p["support"]["passes"] for v in data["views"].values() for p in v["panels"].values())
        assert all(len(v["fits"])==5 for v in data["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact one-production versus acceptance-only alternatives and ambiguity",
            "independent earlier word enumeration and full invented strict parser, scope and decision paths"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    reg = base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,SOURCE)
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
