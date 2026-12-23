"""Evaluate exact width-changing production choices at fixed insertion geometry."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import product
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
from tools import E1495_grammar as compiler, E2156 as parent

base,page,encode,markers=parent.base,parent.page,parent.encode,parent.markers
grouped,memory,spelling=parent.grouped,parent.memory,parent.spelling
SOURCE,VIEWS,HARD_SECONDS=parent.SOURCE,parent.VIEWS,parent.HARD_SECONDS
OUT="results/E2157"
REG="data/metadata/E2157_registration.json"
PROTOCOL="experiments/E2157_WIDTH_CHANGING_PRODUCTION_PROTOCOL.md"
CODE="tools/E2157.py"
PANELS={"WIDTH_CHANGE":(150,20),"SINGLE_CODEPOINT":(150,20),"MULTIPLE_CODEPOINTS":(100,20)}
REFERENCES=parent.REFERENCES
WIDTHS=(1,2,3)
CAP=4096
ALPHABET=frozenset(parent.ALPHABET)
flags=parent.flags


def sites(short,long,audit):
    d=len(long)-len(short)
    assert d in WIDTHS
    if audit:
        return tuple(i for i in range(len(short)+1) if long[:i]+long[i+d:]==short)
    prefix=next((i for i,(a,b) in enumerate(zip(short,long)) if a!=b),len(short))
    suffix=next((i for i,(a,b) in enumerate(zip(reversed(short),reversed(long))) if a!=b),len(short))
    return tuple(range(len(short)-suffix,prefix+1))


def earlier_pairs(rows,audit,budget):
    current_page,current_line=None,None
    ready=[]
    past=defaultdict(dict)
    erased=defaultdict(dict)
    emitted=set()
    for k,r in enumerate(rows):
        p,l,role,w=(r[x] for x in ("page","locus","role","word"))
        if p!=current_page:
            assert current_page is None or p>current_page
            past.clear()
            erased.clear()
            emitted.clear()
            ready.clear()
            current_page,current_line=p,None
        if l!=current_line:
            for item in ready:
                u=item["word"]
                kind=item["role"],flags(u)
                past[kind,len(u)].setdefault(u,item)
                if not audit:
                    for d in WIDTHS:
                        if d<len(u):
                            for pos in range(len(u)-d+1):
                                erased[kind,u[:pos]+u[pos+d:]].setdefault(u,item)
            ready.clear()
            current_line=l
        if k%128==0:
            budget()
        kind=role,flags(w)
        if audit:
            hits={u:item for d in WIDTHS for width in (len(w)-d,len(w)+d)
                  for u,item in past[kind,width].items()}
        else:
            hits=dict(erased[kind,w])
            for d in WIDTHS:
                if d>=len(w):
                    continue
                for pos in range(len(w)-d+1):
                    u=w[:pos]+w[pos+d:]
                    item=past[kind,len(u)].get(u)
                    if item is not None:
                        hits[u]=item
        for u,item in sorted(hits.items()):
            short,long=(r,item) if len(w)<len(u) else (item,r)
            a,b=short["word"],long["word"]
            key=role,a,b
            if key in emitted:
                continue
            where=sites(a,b,audit)
            if where:
                emitted.add(key)
                yield short,long,where,short is item
        ready.append(r)


def walk(table,state,word):
    for c in word:
        state=table[state].get(c)
        if state is None:
            break
    return state


def completions(dfa,short,where,d,audit):
    at=where[0]
    left,right=short[:at],short[at:]
    table,ends=dfa["transitions"],dfa["accepting"]
    start=walk(table,dfa["root"],left)
    assert start is not None
    if audit:
        def paths(state,left):
            if not left:
                tail=walk(table,state,right)
                if tail is not None and ends[tail]:
                    yield ""
                return
            for ch,target in table[state].items():
                if ch in ALPHABET:
                    for suffix in paths(target,left-1):
                        yield ch+suffix
        seq=paths(start,d)
    else:
        frontier=[("",start)]
        for _ in range(d):
            frontier=[(prefix+c,target) for prefix,state in frontier for c,target in table[state].items()
                      if c in ALPHABET]
        seq=(prefix for prefix,state in frontier if (tail:=walk(table,state,right)) is not None and ends[tail])
    candidates=[]
    n=0
    for middle in seq:
        n+=1
        if n>CAP:
            return None
        w=left+middle+right
        if flags(w)==flags(short) and sites(short,w,audit)==where:
            candidates.append(w)
    return tuple(sorted(candidates))


def terminal_changes(word,nodes,rules,d):
    result=set()
    for nt,i,a,b in nodes:
        old=rules[nt][i]
        if any(x[0].isupper() for x in old):
            continue
        assert word[a:b]=="".join(old)
        for rhs in rules[nt]:
            if any(x[0].isupper() for x in rhs):
                continue
            target="".join(rhs)
            if len(target)==b-a+d:
                result.add(word[:a]+target+word[b:])
    return result


def choice_model(rulebook,audit,budget,owned):
    rules,root=rulebook["rules"],rulebook["root"]
    dfa=compiler.compile_rules(rules,root)
    if not owned:
        assert dfa["dfa_states"]==733 and dfa["nfa_states"]==3296
        assert dfa["length_bounds"]==[0,48] and dfa["distinct_words_including_epsilon"]==143124560075240085012
    parse=parent.parser(rulebook,audit)

    @lru_cache(maxsize=16000)
    def allowed(w,where,d):
        budget()
        return completions(dfa,w,where,d,audit)

    @lru_cache(maxsize=20000)
    def edits(w,d):
        status,nodes=parse(w)
        assert status=="RESOLVED"
        return frozenset(terminal_changes(w,nodes,rules,d))

    def inspect(w):
        state=walk(dfa["transitions"],dfa["root"],w)
        accepted=state is not None and dfa["accepting"][state]
        status,_=parse(w)
        assert (status!="OUTSIDE")==accepted
        return status

    def related(short,long,d):
        return short in edits(long,-d) if audit else long in edits(short,d)

    return inspect,allowed,related


def group_record(rows,form,typed,stock,audit,budget):
    inspect,allowed,related=form
    totals=Counter()
    scope=defaultdict(Counter)
    scored=defaultdict(list)
    proof=sha256()
    for k,(a,b,where,short_first) in enumerate(earlier_pairs(rows,audit,budget)):
        short,long,role=a["word"],b["word"],a["role"]
        d=len(long)-len(short)
        labels=("WIDTH_CHANGE","SINGLE_CODEPOINT" if d==1 else "MULTIPLE_CODEPOINTS")
        totals["pairs"]+=1
        totals["short_earlier"]+=int(short_first)
        statuses=inspect(short),inspect(long)
        if "AMBIGUOUS" in statuses or "OUTSIDE" in statuses:
            outcome="ambiguous" if "AMBIGUOUS" in statuses else "outside"
            totals[outcome]+=1
            for label in labels:
                scope[label][outcome]+=1
            continue
        totals["resolved"]+=1
        candidates=allowed(short,where,d)
        if candidates is None:
            totals["censored"]+=1
            for label in labels:
                scope[label]["censored"]+=1
            continue
        known=long in stock
        all_items={}
        dispositions=Counter()
        for w in candidates:
            if (w in stock)!=known:
                continue
            status=inspect(w)
            dispositions["candidate_"+status.lower()]+=1
            if status=="RESOLVED":
                all_items[w]=related(short,w,d)
        assert long in all_items
        informative=len(set(all_items.values()))==2
        for label in labels:
            scope[label].update(dispositions)
            scope[label]["informative" if informative else "uniform"]+=1
        if informative:
            favored=[w for w,x in all_items.items() if x]
            logp={w:typed(w,role)[1] for w in all_items}
            shift=max(logp.values())
            weights={w:exp2(q-shift) for w,q in logp.items()}
            rate=fsum(weights[w] for w in favored)/fsum(weights.values())
            assert 0.<rate<1.
            row=(int(all_items[long]),len(favored)/len(all_items),rate)
            for label in labels:
                scored[label].append(row)
        proof.update(encode([a["locus"],a["i"],b["locus"],b["i"],role,list(where),d,known,short_first]))
        if k%128==0:
            budget()
    assert totals["pairs"]==totals["resolved"]+totals["ambiguous"]+totals["outside"]
    return dict(words=len(rows),counts=dict(totals),identity_sha256=proof.hexdigest(),
        panels={k:dict(counts=dict(scope[k]),n=len(scored[k]),actual=sum(r[0] for r in scored[k]),
                       expected=[fsum(r[i] for r in scored[k]) for i in (1,2)]) for k in PANELS})


def assess(book,panel,seed,audit):
    active={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n,g=sum(r["n"] for r in active.values()),len(active)
    threshold,groups=PANELS[panel]
    ready=n>=threshold and g>=groups
    tests={}
    for i,key in enumerate(REFERENCES):
        res={g:(r["actual"]-r["expected"][i])/r["n"] for g,r in active.items()}
        test=memory.infer(res,seed+i,audit,.03) if ready else dict(status="UNASSESSABLE")
        tests[key]=dict(residual=test,
            observed=fsum(r["actual"]/r["n"] for r in active.values())/g if g else None,
            expected=fsum(r["expected"][i]/r["n"] for r in active.values())/g if g else None)
    return dict(support=dict(slots=n,groups=g,passes=ready),tests=tests)


def verdict(views):
    keys=[t["residual"]["status"] for v in views.values() for t in v["panels"]["WIDTH_CHANGE"]["tests"].values()]
    if "UNASSESSABLE" in keys:
        return "UNASSESSABLE"
    if all(s=="POSITIVE" for s in keys):
        return "WIDTH_CHANGING_EXCESS"
    if all(s in ("NEGATIVE","EQUIVALENT") for s in keys):
        return "NO_REGISTERED_WIDTH_CHANGING_EXCESS"
    return "OPEN_OR_MIXED"


def evaluate(raw,structure,split,folds,audit,budget,checkpoint,owned):
    rules=structure["rules"]
    assert structure["root"]=="NormalWord"
    if not owned:
        assert len(rules)==32 and sum(map(len,rules.values()))==96
    form=choice_model(structure,audit,budget,owned)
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
                book[g]=group_record(groups[g],form,typed,stock,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,words=len(groups[g])))
        assert book.keys()==groups.keys()
        panels={k:assess(book,k,2157000+1000*vi+100*j,audit) for j,k in enumerate(PANELS)}
        result[v]=dict(ledger=book,panels=panels,fits=fits)
    return dict(outcome=verdict(result),views=result,source_policy_counts=policy,protected_access=False)



def qualify():
    g=dict(root="NormalWord",rules=dict(
        NormalWord=[["a","OPT","d"],["a","ALT","d"]],
        OPT=[[],["c"],["cc"]],ALT=[["e"],["ee"]]))
    for audit in (False,True):
        inspect,allowed,related=choice_model(g,audit,lambda:None,True)
        for w in ("ad","acd","aed","accd","aeed"):
            assert inspect(w)=="RESOLVED"
        assert inspect("acfed")=="OUTSIDE"
        assert allowed("ad",(1,),1)==("acd","aed")
        assert allowed("ad",(1,),2)==("accd","aeed")
        assert related("ad","acd",1) and not related("ad","aed",1)
        assert related("ad","accd",2) and not related("ad","aeed",2)
        assert sites("aaaa","aaaaaa",audit)==(0,1,2,3,4)
        assert sites("ca","cccc",audit)==()
        sample=[dict(page="p",locus="x",i=1,role="I",word="ad"),
                dict(page="p",locus="x",i=2,role="I",word="acd"),
                dict(page="p",locus="y",i=1,role="I",word="aeed"),
                dict(page="p",locus="z",i=1,role="I",word="ad")]
        observed=[(a["word"],b["word"],where,before) for a,b,where,before in earlier_pairs(sample,audit,lambda:None)]
        assert observed==[("ad","aeed",(1,),True),("ad","acd",(1,),False)]
        assert not assess({},"WIDTH_CHANGE",2157000,audit)["support"]["passes"]
    for n in range(1,5):
        for t in product("ab",repeat=n):
            short="".join(t)
            for d in WIDTHS:
                for z in product("ab",repeat=n+d):
                    long="".join(z)
                    assert sites(short,long,False)==sites(short,long,True)


def owned_grammar():
    letters=tuple(sorted(ALPHABET))
    head,other=letters[:len(letters)//2],letters[len(letters)//2:]
    return dict(root="NormalWord",rules=dict(
        NormalWord=[["aa","HEAD","TAIL","aa"],["aa","BASE","EXTRA","TAIL","aa"]],
        HEAD=[[x] for x in letters]+[[x+c*d] for x in letters for c in head for d in (1,2)],
        BASE=[[x] for x in letters],
        EXTRA=[[c*d] for c in other for d in (1,2)],
        TAIL=[[x] for x in letters]))


def owned_records():
    letters=tuple(sorted(ALPHABET))
    literal=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in parent.parent.owned_records():
        if not row["view"].endswith("|strict-v1"):
            yield row,split,folds
            continue
        tokens,units,spans=(list(row[k]) for k in ("tokens","units","spans"))
        seed=int(sha256(row["locus_id"].encode("ascii")).hexdigest()[:8],16)
        d=(seed//97)%3
        for i in range(1,len(tokens),2):
            x=letters[(i//2)%6]
            y=letters[(2*i+3)%10]
            c=letters[(seed+i*17)%len(letters)]
            w="aa"+x+c*d+y+"aa"
            nodes=[dict(start=j,end=j+1,code=literal[char],rule_line=1) for j,char in enumerate(w)]
            tokens[i],spans[i],units[i]=w,nodes,[n["code"] for n in nodes]
        yield row | dict(tokens=tokens,spans=spans,units=units),split,folds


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
            for row,split,folds in owned_records():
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
        complete=receipt,checks=["exact epsilon and longer RHS changes, repeated insertion sites and reverse certification",
            "independent earlier word and candidate enumeration and both full invented paths"]))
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
