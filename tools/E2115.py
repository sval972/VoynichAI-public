"""Test uninterrupted choice at ordinary word gaps on whole first pairs."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2109 as inventory

fixed, grouped, memory = inventory.fixed, inventory.grouped, inventory.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
MARGIN, MAX_ORDERS = fixed.MARGIN, inventory.MAX_ORDERS
OUT = "results/E2115"
REG = "data/metadata/E2115_registration.json"
PROTOCOL = "experiments/E2115_ORDINARY_WORD_GAP_HEAD_PROTOCOL.md"
CODE = "tools/E2115.py"
PANELS = {"FULL":(300,20), "UNFAMILIAR":(150,15), "FAMILIAR":(150,15),
          "FIRST_MUTABLE":(150,15), "SECOND_MUTABLE":(150,15)}
PARTS = ("PAIR","FIRST","SECOND_GIVEN_FIRST")
MODELS = ("RESET","CONTINUOUS","ADJUSTED_CONTINUOUS","AFTER_Y")
CONTRASTS = {"CONTINUOUS_OVER_RESET":(1,0), "ADJUSTED_OVER_RESET":(2,0),
             "AFTER_Y_OVER_RESET":(3,0), "ADJUSTED_OVER_AFTER_Y":(2,3)}


def adjacent(rows):
    lines=defaultdict(list)
    for row in rows:
        lines[row["locus"]].append(row)
    result={}
    for line,values in lines.items():
        ordered=sorted(values,key=lambda r:r["i"])
        assert [r["i"] for r in ordered]==list(range(1,len(ordered)+1))
        for previous,current in zip(ordered,ordered[1:]):
            assert all(previous[k]==current[k] for k in ("group","page","fold"))
            if len(previous["word"])>=2:
                result[line,current["i"]]=previous["word"][-2:]
    return result


def continued(law,audit):
    literal=law[:-1,:,:-1]
    mass=1.-law[:-1,:,-1:] if audit else literal.sum(axis=2,keepdims=True)
    rows=literal/mass
    assert rows.min()>0. and np.max(np.abs(rows.sum(axis=2)-1.))<1e-12
    return rows


def head_model(pairs,letters,y,audit):
    m=letters.shape[0]
    donor_counts=np.zeros((m,m),dtype=np.int64)
    observed=np.zeros((2,m,m),dtype=np.int64)
    for (a,b),(f,g) in pairs:
        donor_counts[a,b]+=1
        observed[int(b==y),f,g]+=1
    n=int(donor_counts.sum())
    assert n>0 and observed.sum()==n
    pooled=observed.sum(axis=0)
    reset=(pooled+20/(m*m))/(n+20)
    conditioned=(observed+20*reset)/(observed.sum(axis=(1,2),keepdims=True)+20)

    def direct(a,b):
        return letters[a,b][:,None]*letters[b]

    histories=np.argwhere(donor_counts>0)
    mixture=[donor_counts[a,b]*direct(a,b) for a,b in histories]
    if audit:
        mean=np.array([[fsum(row[i,j] for row in mixture)/n for j in range(m)] for i in range(m)])
    else:
        mean=np.sum(mixture,axis=0)/n
    assert mean.min()>0. and abs(mean.sum()-1.)<1e-12
    assert abs(reset.sum()-1.)<1e-12 and np.max(np.abs(conditioned.sum(axis=(1,2))-1.))<1e-12

    @lru_cache(maxsize=2000)
    def weight(a,b):
        carry=direct(a,b)
        adjusted=reset*carry/mean
        assert abs(carry.sum()-1.)<1e-12 and adjusted.min()>0.
        return np.log2(np.stack((reset,carry,adjusted,conditioned[int(b==y)]))).reshape(4,m*m)

    return weight,dict(fitting_pairs=n,donor_pairs=len(histories),after_y=int(observed[1].sum()))


def comparison(law,logp,head,stock,m,audit,budget):
    logt=np.log2(law)
    background,widths=logp

    @lru_cache(maxsize=8000)
    def cell(free,suffix,familiar):
        budget()
        n=inventory.permutations_count(free)
        assert 1<=n<=MAX_ORDERS
        candidates=[v+suffix for v in inventory.multiset_orders(free,audit)]
        assert len(candidates)==len(set(candidates))==n
        roster=[w for w in candidates if (w in stock)==familiar]
        assert roster
        words=np.array(roster,dtype=np.intp)
        width=words.shape[1]
        pos=widths.get(width)
        body=words[:,2:-2]
        position=background[body] if pos is None else pos[np.arange(width-4)[None,:],body]
        edges=logt[words[:,:-2],words[:,1:-1],words[:,2:]]
        if audit:
            position,edges=position[:,::-1],edges[:,::-1]
        bits=position.sum(axis=1)+edges.sum(axis=1)
        top=bits.max()
        relative=np.exp2(bits-top)
        ids=m*words[:,0]+words[:,1]
        if audit:
            components=defaultdict(list)
            for ident,value in zip(ids,relative,strict=True):
                components[int(ident)].append(value)
            count=np.array(sorted(components),dtype=np.intp)
            sums=np.array([fsum(components[j]) for j in count])
        else:
            total=np.bincount(ids,weights=relative,minlength=m*m)
            count=np.flatnonzero(total)
            sums=total[count]
        assert sums.min()>0.
        return count,np.log2(sums)

    def score(word,donor,free,familiar):
        ids,body=cell(free,word[-2:],familiar)
        required=word[0]*m+word[1]
        matches=np.flatnonzero(ids==required)
        assert len(matches)==1 and familiar==(word in stock)
        use=int(matches[0])
        first_mask=ids//m==word[0]
        if len(ids)==1:
            return (1,1,1),((0.,)*4,)*3
        all_weight=head(*donor)[:,ids]+body
        peak=all_weight.max(axis=1)
        probabilities=np.exp2(all_weight-peak[:,None])
        terms=np.column_stack((probabilities.sum(axis=1),probabilities[:,first_mask].sum(axis=1),
                              probabilities[:,use]))
        all_mass,first,correct=np.log2(terms).T
        pair,initial,remaining=correct-all_mass,first-all_mass,correct-first
        assert np.max(np.abs(pair-initial-remaining))<1e-10
        assert max(np.max(x) for x in (pair,initial,remaining))<1e-10
        return (len(ids),len(set(ids//m)),int(first_mask.sum())),tuple(tuple(v) for v in (pair,initial,remaining))
    return score


def fit(rows,audit,budget):
    alphabet,index=fixed.typed.ALPHABET,fixed.typed.INDEX
    stock={tuple(index[c] for c in r["word"]) for r in rows}
    earlier=adjacent(rows)
    roles=defaultdict(list)
    heads=defaultdict(list)
    for r in rows:
        word=tuple(index[c] for c in r["word"])
        role=r["role"]
        roles[role].append(word)
        previous=earlier.get((r["locus"],r["i"]))
        if previous is not None and len(word)>=5:
            heads[role].append((tuple(index[c] for c in previous),word[:2]))
    models,meta={},{}
    for role,words in sorted(roles.items()):
        if role=="SECOND":
            # The previous physical first word is intentionally outside the noninitial tape.
            assert not heads[role]
            meta[role]=dict(words=len(words),fitting_pairs=0,donor_pairs=0,after_y=0)
            continue
        _,laws=grouped.transitions(words,alphabet,audit)
        coupling,details=head_model(heads[role],continued(laws[1],audit),index["y"],audit)
        position=inventory.position_fit(words,len(alphabet),audit)
        models[role]=comparison(laws[1],position,coupling,stock,len(alphabet),audit,budget)
        meta[role]=details|dict(words=len(words))
        budget()
    return models,stock,dict(stock_size=len(stock),roles=meta)


def group_record(rows,models,stock,budget):
    index=fixed.typed.INDEX
    previous=adjacent(rows)
    counts=dict(no_previous=0,short=0,invariant=0,capped=0,singleton=0,informative=0,
                unfamiliar=0,familiar=0,first_mutable=0,second_mutable=0)
    records=defaultdict(list)
    identity=sha256()
    for j,row in enumerate(rows):
        if j%128==0:
            budget()
        location=row["locus"],row["i"]
        if location not in previous:
            counts["no_previous"]+=1
            continue
        word=tuple(index[c] for c in row["word"])
        if len(word)<5:
            counts["short"]+=1
            continue
        group=tuple(sorted(word[:-2]))
        orders=inventory.permutations_count(group)
        if orders==1:
            counts["invariant"]+=1
            continue
        if orders>MAX_ORDERS:
            counts["capped"]+=1
            continue
        donor=tuple(index[c] for c in previous[location])
        familiar=word in stock
        (n,first,second),scores=models[row["role"]](word,donor,group,familiar)
        if n==1:
            counts["singleton"]+=1
            continue
        kind="FAMILIAR" if familiar else "UNFAMILIAR"
        records["FULL"].append(scores)
        records[kind].append(scores)
        counts["informative"]+=1
        counts[kind.lower()]+=1
        for tag,available in (("FIRST_MUTABLE",first),("SECOND_MUTABLE",second)):
            if available>1:
                records[tag].append(scores)
                counts[tag.lower()]+=1
        identity.update(encode([location,row["role"],sha256(encode([word,donor])).hexdigest(),
                                n,first,second,familiar]))
    reasons=("no_previous","short","invariant","capped","singleton","informative")
    assert sum(counts[k] for k in reasons)==len(rows)
    assert counts["informative"]==counts["familiar"]+counts["unfamiliar"]
    book={}
    for panel in PANELS:
        points=records[panel]
        sums={part:[fsum(v[i][j] for v in points) for j in range(len(MODELS))] for i,part in enumerate(PARTS)}
        assert all(abs(a-b-c)<1e-9 for a,b,c in zip(*(sums[x] for x in PARTS),strict=True))
        book[panel]=dict(n=len(points),sums=sums)
    return dict(panels=book,counts=counts,all_words=len(rows),identity_sha256=identity.hexdigest())


def assess(book,panel,seed,audit):
    cells={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    slots,groups=sum(r["n"] for r in cells.values()),len(cells)
    words,blocks=PANELS[panel]
    eligible=slots>=words and groups>=blocks
    tests={}
    for j,part in enumerate(PARTS):
        decisions={}
        for k,(label,(plus,minus)) in enumerate(CONTRASTS.items()):
            points={g:(r["sums"][part][plus]-r["sums"][part][minus])/r["n"] for g,r in cells.items()}
            decisions[label]=memory.infer(points,seed+10*j+k,audit,MARGIN) if eligible else dict(
                status="UNASSESSABLE")
        tests[part]=decisions
    return dict(support=dict(slots=slots,groups=groups,passes=eligible),tests=tests)


def verdict(views):
    statuses=tuple(v["panels"]["FULL"]["tests"]["PAIR"]["CONTINUOUS_OVER_RESET"]["status"]
                   for v in views.values())
    if "UNASSESSABLE" in statuses:
        return "UNASSESSABLE"
    outcomes={"POSITIVE":"CONTINUOUS_HEAD_FAVORED","NEGATIVE":"RESET_HEAD_FAVORED",
              "EQUIVALENT":"PRACTICAL_PARITY"}
    return outcomes.get(statuses[0],"OPEN_OR_MIXED") if statuses[0]==statuses[1] else "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    recorded=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=recorded[v]
        assert len(rows)==(5000,12676)[vi]
        ids=sorted({r["fold"] for r in rows})
        assert len(ids)==5
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book,fits={},{}
        for h in ids:
            build=[r for r in rows if r["fold"]!=h]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==h}
            assert train and held and not train&held and train|held==set(groups)
            models,stock,evidence=fit(build,audit,budget)
            fits[str(h)]=dict(train=sorted(train),held=sorted(held),train_slots=len(build),fit=evidence,
                              stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=group_record(groups[g],models,stock,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["counts"]["informative"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2115000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)
def qualify():
    from itertools import permutations
    inventory.qualify()
    alphabet=("a","b","y")
    fit_words=["ababby","abbaby","yabbay","ayabby","aabyby","aayyby"]*25
    letters=[tuple(alphabet.index(c) for c in w) for w in fit_words]
    roster=[((0,2),(1,0))]*20+[((0,1),(0,1))]*18+[((2,0),(0,2))]*14
    free=(0,0,1,2)
    suffix=(1,2)
    words=sorted({v+suffix for v in permutations(free)})
    stock=set(words[::3])
    background=np.array([.5,.3,.2])
    for audit in (False,True):
        _,table=grouped.transitions(letters,alphabet,audit)
        model=table[1]
        head, details=head_model(roster,continued(model,audit),2,audit)
        assert details==dict(fitting_pairs=52,donor_pairs=3,after_y=20)
        evaluate=comparison(model,(np.log2(background),{}),head,stock,3,audit,lambda:None)
        for word in words:
            familiar=word in stock
            candidates=[w for w in words if (w in stock)==familiar]
            expected=set(w[:2] for w in candidates)
            donor=(0,2)
            nums={}
            for w in candidates:
                w0,w1=w[:2]
                weight=prod(model[a,b,c] for a,b,c in zip(w,w[1:],w[2:]))*prod(background[c] for c in w[2:-2])
                nums.setdefault(w[:2],np.zeros(4))
                nums[w[:2]]+=weight*np.exp2(head(*donor)[:,3*w0+w1])
            sizes, scores=evaluate(word,donor,free,familiar)
            assert sizes==(len(expected),len({h[0] for h in expected}),sum(h[0]==word[0] for h in expected))
            whole=np.sum(list(nums.values()),axis=0)
            prefix=np.sum([x for h,x in nums.items() if h[0]==word[0]],axis=0)
            answer=nums[word[:2]]
            for i,truth in enumerate((answer/whole,prefix/whole,answer/prefix)):
                assert np.max(np.abs(np.exp2(scores[i])-truth))<1e-13
        assert np.max(np.abs(head(0,2)-head(0,1)))>.01
        hit={v:dict(panels={"FULL":dict(tests={"PAIR":{"CONTINUOUS_OVER_RESET":
                 dict(status="NEGATIVE")}})}) for v in VIEWS}
        assert verdict(hit)=="RESET_HEAD_FAVORED"


def verify_producer_receipt(out, freeze, expected_path):
    fixed.verify_producer_receipt(out, freeze, expected_path)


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
            for r, split, folds in grouped.owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("FULL","UNFAMILIAR"))
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact matched first-pair, first-sign and conditional second normalizers",
                     "all-glyph carry, donor-calibrated and previous-y positive controls",
                     "full invented disjoint physical fit and original gap attachment"]))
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
