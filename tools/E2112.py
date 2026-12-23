"""Test sign-order effects of a documented same-width historical expansion."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2099 as historical, E2109 as inventory

base, page, encode = historical.base, historical.page, historical.encode
intervention, memory = historical.intervention, historical.memory
SOURCE, MARGIN = historical.SOURCE, historical.MARGIN
START, STOP, ALPHABET_SIZE = historical.START, historical.STOP, historical.ALPHABET_SIZE
OUT = "results/E2112"
REG = "data/metadata/E2112_registration.json"
PROTOCOL = "experiments/E2112_HISTORICAL_FIXED_INVENTORY_ORDER_PROTOCOL.md"
CODE = "tools/E2112.py"
HARD_SECONDS = 240
PANELS = {"STABLE_ENDS":(150,15), "ALL_EDGES":(200,25), "STABLE_MEMBERSHIP":(150,15)}
MAX_ORDERS = inventory.MAX_ORDERS


def role_law(counts, audit):
    targets, edges, triples = Counter(), Counter(), Counter()
    free, position, widths = Counter(), Counter(), Counter()
    for word,n in sorted(counts.items()):
        tape = (START,*word,STOP)
        targets.update({c:m*n for c,m in Counter(tape[1:]).items()})
        if audit:
            for j in range(1,len(tape)):
                edges[tape[j-1],tape[j]] += n
                if j>=2:
                    triples[tape[j-2],tape[j-1],tape[j]] += n
        else:
            for a,b in zip(tape,tape[1:]):
                edges[a,b] += n
            for a,b,c in zip(tape,tape[1:],tape[2:]):
                triples[a,b,c] += n
        if len(word)>=6:
            widths[len(word)] += n
            for j,c in enumerate(word[2:-2]):
                position[len(word),j,c] += n
                free[c] += n
    one_total, two_total = Counter(), Counter()
    for (a,b), n in edges.items():
        one_total[a]+=n
    for (a,b,c), n in triples.items():
        two_total[a,b]+=n
    target_n, free_n = targets.total(), free.total()
    assert targets[STOP]==counts.total() and target_n>0

    @lru_cache(maxsize=20000)
    def both(a,b,c):
        background=(targets[c]+1/ALPHABET_SIZE)/(target_n+1)
        short=(edges[b,c]+20*background)/(one_total[b]+20)
        long=(triples[a,b,c]+20*short)/(two_total[a,b]+20)
        assert min(short,long)>0 and max(short,long)<1.
        return short,long

    @lru_cache(maxsize=20000)
    def next_bits(a,b,c):
        short,long = both(a,b,c)
        stop_short,stop_long = both(a,b,STOP)
        if audit:
            very_short = log2(short)+log2(1-stop_long)-log2(1-stop_short)
        else:
            very_short = log2(short*(1-stop_long)/(1-stop_short))
        return very_short,log2(long)

    @lru_cache(maxsize=20000)
    def weight(word):
        n = len(word)
        positions = []
        for j,c in enumerate(word[2:-2]):
            back=(free[c]+1/(ALPHABET_SIZE-1))/(free_n+1)
            positions.append(log2((position[n,j,c]+20*back)/(widths[n]+20)))
        pose = fsum(reversed(positions) if audit else positions)
        terms=[next_bits(a,b,c) for a,b,c in zip(word,word[1:],word[2:])]
        if audit:
            terms=terms[::-1]
        return tuple(pose+fsum(z[k] for z in terms) for k in range(2))

    return weight,dict(words=counts.total(),types=len(counts),edge_cells=len(edges),triple_cells=len(triples),
                       eligible_positions=free_n)


def class_model(weight, stock, audit, budget):
    @lru_cache(maxsize=8000)
    def support(prefix,middle,suffix):
        budget()
        total = inventory.permutations_count(middle)
        assert 1 < total <= MAX_ORDERS
        candidates=[prefix+"".join(order)+suffix for order in inventory.multiset_orders(middle,audit)]
        assert len(candidates)==len(set(candidates))==total
        weighted=[(w in stock,weight(w)) for w in candidates]
        out=[]
        for rows in ([z for _,z in weighted], [z for yes,z in weighted if not yes],
                     [z for yes,z in weighted if yes]):
            denom=[]
            if rows:
                for column in zip(*rows,strict=True):
                    top=max(column)
                    denom.append(top+log2(fsum(2**(z-top) for z in column)))
            out.append((len(rows),denom))
        assert out[0][0]==out[1][0]+out[2][0]
        return out

    def evaluate(word, middle):
        counts=support(word[:2],middle,word[-2:])
        belongs=word in stock
        raw=weight(word)
        score={}
        for label,(n,denom) in (("ALL",counts[0]),("MEMBER",counts[1+belongs])):
            bits=tuple(x-v for x,v in zip(raw,denom,strict=True))
            assert max(bits)<1e-9
            if n==1:
                assert max(map(abs,bits))<1e-9
                bits=(0.,0.)
            score[label]=(n,bits[1]-bits[0])
        return score,belongs
    return evaluate


def fit(rosters,build,audit,budget):
    rows=defaultdict(Counter)
    train=set(build)
    for p in sorted(rosters) if audit else build:
        for _,_,r,a,b in rosters[p]:
            rows[r].update((a,b))
    if audit:
        for p in sorted(rosters.keys()-train):
            for _,_,r,a,b in rosters[p]:
                rows[r].subtract((a,b))
    stock = {word for cnt in rows.values() for word,n in cnt.items() if n>0}
    views, evidence = {},{}
    for r,counts in sorted(rows.items()):
        selected=+counts
        if selected:
            weight,meta=role_law(selected,audit)
            views[r]=class_model(weight,stock,audit,budget)
            evidence[r]=meta
        budget()
    digest=sha256(encode(sorted(stock))).hexdigest()
    return views,dict(roles=evidence,stock_size=len(stock),stock_sha256=digest)


def page_entry(rows, models, budget):
    notes=Counter()
    panels=defaultdict(list)
    digest=sha256()
    for _,ident,role,a,b in rows:
        if a==b:
            notes["unchanged"]+=1
            continue
        notes["treated"]+=1
        assert len(a)==len(b)
        if len(a)<6:
            notes["short"]+=1
            continue
        m1,m2=(tuple(sorted(x[2:-2])) for x in (a,b))
        n1,n2=map(inventory.permutations_count,(m1,m2))
        if max(n1,n2)>MAX_ORDERS:
            notes["capped"]+=1
            continue
        if min(n1,n2)<2:
            notes["invariant"]+=1
            continue
        budget()
        before,member_a=models[role](a,m1)
        after,member_b=models[role](b,m2)
        notes["paired_mobile"]+=1
        notes["membership_switch"]+=int(member_a!=member_b)
        same=a[:2]==b[:2] and a[-2:]==b[-2:]
        pair=(before["ALL"][1],after["ALL"][1])
        panels["ALL_EDGES"].append(pair)
        if same:
            notes["stable_edges"]+=1
            panels["STABLE_ENDS"].append(pair)
            if member_a==member_b and min(before["MEMBER"][0],after["MEMBER"][0])>=2:
                panels["STABLE_MEMBERSHIP"].append((before["MEMBER"][1],after["MEMBER"][1]))
                notes["stable_membership_mobile"]+=1
        digest.update(encode([ident,role,len(a),sha256(encode([a,b])).hexdigest(),
                              n1,n2,same,member_a,member_b,before["MEMBER"][0],after["MEMBER"][0]]))
    assert notes["treated"]+notes["unchanged"]==len(rows)
    assert notes["treated"]==sum(notes[k] for k in ("short","capped","invariant","paired_mobile"))
    result={}
    for p in PANELS:
        paired=panels[p]
        before,after,delta=fsum(a for a,_ in paired),fsum(b for _,b in paired),fsum(b-a for a,b in paired)
        assert abs(after-before-delta)<1e-9
        result[p]=dict(n=len(paired),before=before,after=after,delta=delta)
    return dict(all_words=len(rows),counts=dict(sorted(notes.items())),proof=digest.hexdigest(),panels=result)


def assess(book,panel,seed,audit):
    admitted={k:v["panels"][panel] for k,v in book.items() if v["panels"][panel]["n"]}
    count,pages=sum(v["n"] for v in admitted.values()),len(admitted)
    a,b=PANELS[panel]
    ok=count>=a and pages>=b
    result=dict(status="UNASSESSABLE")
    if ok:
        result=memory.infer({k:v["delta"]/v["n"] for k,v in admitted.items()},seed,audit,MARGIN)
    return dict(support=dict(treated_pairs=count,page_events=pages,passes=ok),test=result,
                means={key:fsum(v[key]/v["n"] for v in admitted.values())/pages if pages else None
                       for key in ("before","after")})


def evaluate(raw,audit,budget,checkpoint,owned):
    rosters,inventories,census,unassigned=historical.intake(raw,audit,checkpoint,owned)
    eligible={p for p,rows in rosters.items() if rows}
    order=sorted(eligible,key=lambda p:(sha256(encode(p)).hexdigest(),p))
    folds=[order[i::5] for i in range(5)]
    assert all(folds)
    evidence,book={},{}
    for i,hold in enumerate(folds):
        build=sorted(eligible-set(hold))
        train_slots=sum(len(rosters[p]) for p in build)
        models,meta=fit(rosters,build,audit,budget)
        assert sum(z["words"] for z in meta["roles"].values())==2*train_slots
        evidence[str(i)]=dict(train=build,held=sorted(hold),train_slots=train_slots,fit=meta)
        checkpoint(dict(stage="FIT_SEALED",fold=i,train_slots=train_slots))
        for p in sorted(hold):
            assert p not in book
            rec=page_entry(rosters[p],models,budget)
            assert rec["counts"].get("treated",0)==inventories[p]["counts"].get("treated_words",0)
            book[p]=rec
            checkpoint(dict(stage="PAGE_COMPLETE",page=p,source_slots=rec["all_words"]))
    assert set(book)==eligible
    panels={k:assess(book,k,2112000+j,audit) for j,k in enumerate(PANELS)}
    return dict(outcome=panels["STABLE_ENDS"]["test"]["status"],panels=panels,fits=evidence,ledger=book,
                page_inventories=inventories,census=census,unassigned=unassigned,protected_access=False)


def qualify():
    from itertools import permutations
    specs=Counter({"ababbcde":180,"abbabcde":15,"abbbacde":4,"abaaacde":20,"cdabbbef":13,"abèbbcdf":7})
    stock=set(specs)
    for audit in (False,True):
        weight, _=role_law(specs,audit)
        test=class_model(weight,stock,audit,lambda:None)
        for word in ("ababbcde","abbabcde","abbabcdf","abΩabbde"):
            middle=tuple(sorted(word[2:-2]))
            all_words=sorted({word[:2]+"".join(x)+word[-2:] for x in permutations(middle)})
            reports,known=test(word,middle)
            for tag, roster in (("ALL",all_words),("MEMBER",[w for w in all_words if (w in stock)==known])):
                paths=[weight(w) for w in roster]
                w=weight(word)
                independent=[w[i]-log2(fsum(2**p[i] for p in paths)) for i in range(2)]
                assert reports[tag][0]==len(roster)
                assert abs(reports[tag][1]-(independent[1]-independent[0]))<1e-11
        before=test("ababbcde",tuple(sorted("abbc")))[0]["ALL"][1]
        after=test("abbbacde",tuple(sorted("bbac")))[0]["ALL"][1]
        assert before-after > .1
        proof=[dict(n=20,before=0.,after=4.,delta=4.),dict(n=20,before=4.,after=0.,delta=-4.),
               dict(n=20,before=4.,after=4.,delta=0.)]
        for row,want in zip(proof,("POSITIVE","NEGATIVE","EQUIVALENT"),strict=True):
            book={str(p):dict(panels={"STABLE_ENDS":row}) for p in range(25)}
            assert assess(book,"STABLE_ENDS",2112000,audit)["test"]["status"]==want


def fixture():
    i=0
    for p in range(124):
        title=f"owned-{p:03d}"
        for l in range(70):
            line=f"line-{l:02d}"
            plain,marked=intervention.previous.plain,intervention.known.prior.example
            yield plain(title,line,i,"primus")
            i+=1
            if l%2==0:
                yield marked(title,line,i,["aba","ccz"],[("x","y")])
            else:
                yield plain(title,line,i,"abayccz")
            i+=1
            for word in ("ababccz","abcyacz","abaxccz","abxxacz"):
                yield plain(title,line,i,word)
                i+=1
            yield marked(title,line,i,["aba","cd"],[("x","qe")])
            i+=1
            if l in (3,4):
                yield plain(title,line,i,"optional") | dict(status="excluded",reason="owned line exclusion")
                i+=1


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
        assert a["panels"]["STABLE_ENDS"]["support"]["passes"] and a["census"]["excluded"]==248
        assert a["census"]["width_changing"]==124*70
        assert len(a["ledger"])==124
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["stable-edge written and expanded ordering and membership normalizers",
            "planted positive, negative and equivalent effect summaries",
            "full paired archive including untouched wider expansions and original gaps"]))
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
