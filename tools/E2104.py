"""Test one-sign novelty inside an exact unfamiliar word-shape class."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2098 as typed, E2101 as relation

edge,memory,grouped=typed.edge,typed.memory,typed.grouped
base,page,encode,markers=relation.base,relation.page,relation.encode,relation.markers
spelling=relation.spelling
SOURCE,VIEWS=relation.SOURCE,relation.VIEWS
OUT="results/E2104"
REG="data/metadata/E2104_registration.json"
PROTOCOL="experiments/E2104_UNFAMILIAR_NEAR_VARIANTS_PROTOCOL.md"
CODE="tools/E2104.py"
HARD_SECONDS=240
REFERENCES=relation.REFERENCES
SCOPES=("ALL","WITHIN_LINE")
MARGIN=F(1,50)
MINIMUM=(120,20)


def fitting(rows,cap,audit,budget):
    group_score, _, shapes, _, proof = edge.fitted(rows,cap,audit,budget)
    stock={r["word"] for r in rows}
    train_by_role=defaultdict(list)
    for r in rows:
        train_by_role[r["role"]].append(tuple(typed.INDEX[c] for c in r["word"]))
    scores={}
    for role, words in train_by_role.items():
        begin,tables=grouped.transitions(words,typed.ALPHABET,audit)
        scores[role]=typed.project_model(begin,tables[1],stock,shapes[role],cap,typed.INDEX,audit)[0]
        budget()

    @lru_cache(maxsize=24000)
    def q(word,role):
        return scores[role](word),group_score(word,role)
    return q,shapes,proof


def shape_key(w):
    return len(w),*memory.flags(w)


def novel_variants(word,stock,audit,alphabet=typed.ALPHABET):
    q,y=memory.flags(word)
    if audit:
        choices={word[:i]+c+word[i+1:] for i,a in enumerate(word) for c in alphabet if a!=c}
        return tuple(sorted(w for w in choices if w not in stock and memory.flags(w)==(q,y)))
    choices=[]
    for i,a in enumerate(word):
        for c in alphabet:
            if a==c or (i==0 and (c=="q")!=q) or (i==len(word)-1 and (c=="y")!=y):
                continue
            w=word[:i]+c+word[i+1:]
            if w not in stock:
                choices.append(w)
    return tuple(sorted(choices))


def shape_spaces(cell,alphabet):
    n,q,y=cell
    if n==1:
        return sum(memory.flags(c)==(q,y) for c in alphabet)
    m=len(alphabet)
    return (1 if q else m-1)*(1 if y else m-1)*m**(n-2)


def conditional(q,role,candidates,mass):
    assert candidates and mass>0.
    chances=[fsum(q(w,role)[i] for w in candidates)/mass for i in range(len(REFERENCES))]
    assert all(0.<x<1. for x in chances)
    return tuple(chances)


def recent_histories(rows,audit):
    tapes=defaultdict(list)
    if audit:
        for r in rows:
            tapes[r["page"],r["role"]].append(r)
        for tape in tapes.values():
            for i in range(1,len(tape)):
                yield tuple(tape[j] for j in range(i-1,max(-1,i-4),-1)),tape[i]
    else:
        for r in rows:
            key=r["page"],r["role"]
            recent=tapes[key]
            if recent:
                yield tuple(reversed(recent)),r
            recent.append(r)
            if len(recent)>3:
                del recent[0]


def known_anchor(history,key,stock):
    return next(((lag,row) for lag,row in enumerate(history,1)
                 if row["word"] in stock and shape_key(row["word"])==key),None)


def group_record(rows,fit,stock,known_sizes,audit,budget):
    q,shapes,_=fit

    @lru_cache(maxsize=1000)
    def choice(word,role):
        key=shape_key(word)
        n=shape_spaces(key,typed.ALPHABET)-known_sizes[key]
        variants=novel_variants(word,stock,audit)
        assert 0<=len(variants)<=n and n>0
        if 0<len(variants)<n:
            return variants,n,conditional(q,role,variants,shapes[role][*key,False])
        return variants,n,None

    census=dict(earlier=0,no_known_prior=0,known_target=0,other_shape=0,conditional=0,
                deterministic_zero=0,deterministic_one=0,informative=0)
    points=defaultdict(list)
    lag_counts=[0,0,0]
    proof=sha256()
    rank={(r["locus"],r["i"]):i for i,r in enumerate(rows)}
    assert len(rank)==len(rows)
    for i,(recent,r) in enumerate(sorted(recent_histories(rows,audit),key=lambda d:rank[d[1]["locus"],d[1]["i"]])):
        if i%128==0:
            budget()
        census["earlier"]+=1
        w,role=r["word"],r["role"]
        if w in stock:
            census["known_target"]+=1
            continue
        if not any(row["word"] in stock for row in recent):
            census["no_known_prior"]+=1
            continue
        chosen=known_anchor(recent,shape_key(w),stock)
        if chosen is None:
            census["other_shape"]+=1
            continue
        lag,old=chosen
        a=old["word"]
        census["conditional"]+=1
        near,n,probability=choice(a,role)
        realized=int(w in near)
        local=old["locus"]==r["locus"] and old["i"]+1==r["i"]
        proof.update(encode([r["locus"],r["i"],old["locus"],old["i"],role,lag,len(near),n,
                             sha256(encode([a,w])).hexdigest(),realized,local]))
        if probability is None:
            case=int(len(near)==n)
            assert realized==case
            census["deterministic_one" if case else "deterministic_zero"]+=1
            continue
        census["informative"]+=1
        lag_counts[lag-1]+=1
        points["ALL"].append((realized,probability))
        if local:
            points["WITHIN_LINE"].append((realized,probability))
    assert census["conditional"]==census["deterministic_one"]+census["deterministic_zero"]+census["informative"]
    assert census["earlier"]==sum(census[k] for k in ("no_known_prior","known_target","other_shape","conditional"))
    panels={}
    for scope in SCOPES:
        p=points[scope]
        observed=sum(v for v,_ in p)
        expected=[fsum(b[j] for _,b in p) for j in range(len(REFERENCES))]
        direct=[fsum(v-b[j] for v,b in p) for j in range(len(REFERENCES))]
        effects=[observed-z for z in expected] if audit else direct
        assert max(abs(z-w) for z,w in zip(effects,direct,strict=True))<1e-9
        panels[scope]=dict(n=len(p),observed=observed,expected=expected,effect=effects)
    return dict(panels=panels,census=census,lag_counts=lag_counts,all_words=len(rows),identity_sha256=proof.hexdigest())


def assess(book,scope,seed,audit):
    cells={g:r["panels"][scope] for g,r in book.items() if r["panels"][scope]["n"]}
    n=sum(x["n"] for x in cells.values())
    count=sum(x["observed"] for x in cells.values())
    eligible=n>=MINIMUM[0] and len(cells)>=MINIMUM[1]
    expected=[fsum(x["expected"][j]/x["n"] for x in cells.values())/len(cells) for j in range(len(REFERENCES))] if cells else None
    observed=fsum(x["observed"]/x["n"] for x in cells.values())/len(cells) if cells else None
    out=dict(support=dict(slots=n,groups=len(cells),events=count,event_groups=sum(x["observed"]>0 for x in cells.values()),
                          passes=eligible),observed=observed,expected=expected,tests={})
    for j,ref in enumerate(REFERENCES):
        out["tests"][ref]=(memory.infer({g:x["effect"][j]/x["n"] for g,x in cells.items()},seed+j,audit,MARGIN)
                            if eligible else dict(status="UNASSESSABLE"))
    return out


def verdict(views):
    states=[v["panels"]["ALL"]["tests"][ref]["status"] for v in views.values() for ref in REFERENCES]
    if all(x=="POSITIVE" for x in states):
        return "EXCESS_UNFAMILIAR_NEAR_SPELLINGS"
    if all(x=="NEGATIVE" for x in states):
        return "UNFAMILIAR_NEAR_SPELLING_AVOIDANCE"
    if all(x=="EQUIVALENT" for x in states):
        return "UNFAMILIAR_NEAR_PARITY"
    return "UNASSESSABLE" if "UNASSESSABLE" in states else "OPEN"
def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    original = grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=original[v]
        assert len(rows)==(5000,12676)[vi]
        cap=max(len(r["word"]) for r in rows)
        ids=sorted({r["fold"] for r in rows})
        assert len(ids)==5
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book, receipts = {}, {}
        for h in ids:
            build=[r for r in rows if r["fold"]!=h]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==h}
            assert train and held and not train&held and train|held==set(groups)
            fit=fitting(build,cap,audit,budget)
            stock={r["word"] for r in build}
            known_sizes=Counter(map(shape_key,stock))
            receipts[str(h)] = dict(train=sorted(train),held=sorted(held),train_slots=len(build),shared_shape=fit[-1],
                                    stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=group_record(groups[g],fit,stock,known_sizes,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["panels"]["ALL"]["n"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2104000+1000*vi+100*j,audit) for j,p in enumerate(SCOPES)},
                      ledger=book,fits=receipts,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def fixture():
    groups={"da":"Z1","ai":"Z2","ee":"Z3","ol":"Z4","ch":"Z5","in":"Z6","ab":"Z7","ra":"Z8","dy":"Z9"}
    literals=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in grouped.owned_records():
        if len(row["tokens"])>=6:
            fold=row["fold"]
            salt="fghjk"[fold]
            anchor="ababababd"
            local=sha256(encode(row["locus_id"])).digest()[0]%2==0
            target=("abababab" if local else "dddddddd")+salt
            tokens,units,spans=(list(row[k]) for k in ("tokens","units","spans"))
            for i,w in enumerate((anchor,target),2):
                at=0
                pieces=[]
                while at<len(w):
                    code=groups.get(w[at:at+2])
                    length=2 if code else 1
                    pieces.append(dict(start=at,end=at+length,code=code or literals[w[at]],rule_line=1))
                    at+=length
                tokens[i]=w
                units[i]=[p["code"] for p in pieces]
                spans[i]=pieces
            row=row|dict(tokens=tokens,units=units,spans=spans)
        yield row,split,folds


def qualify():
    from itertools import product

    letters=tuple("aqy")
    known={"a","aa","qa","aaaq","qyy"}
    for n in range(1,5):
        words=tuple("".join(z) for z in product(letters,repeat=n))
        for a in words:
            form=shape_key(a)
            background={w for w in words if shape_key(w)==form}
            assert len(background)==shape_spaces(form,letters)
            expected=tuple(sorted(w for w in background-known if sum(c!=d for c,d in zip(a,w,strict=True))==1))
            assert novel_variants(a,known,False,letters)==novel_variants(a,known,True,letters)==expected
    p=(F(1,6),F(1,4),F(1,12),F(1,2))
    # Candidate 2 is unfamiliar and near. Candidate 3 is unfamiliar and distant.
    b=p[2]/(p[2]+p[3])
    for h in (F(0),F(1,5),F(9,10)):
        familiar=tuple((1-h)*x+h*(F(1,2) if j<2 else 0) for j,x in enumerate(p))
        assert sum(familiar)==1
        assert familiar[2]/(familiar[2]+familiar[3])==b
        extend=tuple((1-h)*x+h*int(j==2) for j,x in enumerate(p))
        assert sum(extend)==1 and extend[2]/(extend[2]+extend[3])>=b
        assert (extend[2]/(extend[2]+extend[3])>b)==bool(h)
    fake=conditional(lambda w,r:(.04,.03),"role",("aa",),.26)
    assert fake==(.04/.26,.03/.26)
    stream=[dict(page="r",role="C",word=w) for w in ("aa","qq","aaa","q","aay")]
    for audit in (False,True):
        pairings=list(recent_histories(stream,audit))
        assert len(pairings)==4 and len(pairings[-1][0])==3
        earlier=known_anchor(pairings[-1][0],shape_key("aaa"),{"aa","aaa"})
        assert earlier==(2,stream[2])
        assert known_anchor(pairings[-1][0],shape_key("aa"),{"aa","aaa"}) is None
    assert assess({},"ALL",2104000,True)["tests"]["GROUP2"]["status"]=="UNASSESSABLE"


def verify_producer_receipt(out, freeze, expected_path):
    spelling.verify_producer_receipt(out, freeze, expected_path)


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
        assert len(encode(result)) < 8 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(v["panels"]["ALL"]["support"]["passes"] and v["panels"]["ALL"]["support"]["events"]>=20
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact unfamiliar conditional equality and edited alternative",
                     "construct all finite sign substitutions in an exact unfamiliar shape",
                     "full original roster with novel targets exclusive to each held fold"]))
    print(out + "/qualification.json")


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
        verify_producer_receipt(OUT, freeze, next(iter(SOURCE)))
    result = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
