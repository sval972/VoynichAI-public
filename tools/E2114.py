"""Localize longer literal choice using the same latent grouping prior."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2109 as inventory

fixed, grouped, memory = inventory.fixed, inventory.grouped, inventory.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
MARGIN = fixed.MARGIN
OUT = "results/E2114"
REG = "data/metadata/E2114_registration.json"
PROTOCOL = "experiments/E2114_INSIDE_CROSS_GROUP_CONTEXT_PROTOCOL.md"
CODE = "tools/E2114.py"
PANELS = inventory.PANELS | {"ACTIVE_UNFAMILIAR":(150,15)}
MODELS = ("BASE","INSIDE","CROSS","BOTH")
CONTRASTS = {"ADD_CROSS":(3,1), "ADD_INSIDE":(3,2), "BOTH_OVER_BASE":(3,0),
             "INSIDE_OVER_BASE":(1,0), "CROSS_OVER_BASE":(2,0)}
MAX_ORDERS = inventory.MAX_ORDERS


def path_masses(word,start,rows,parts,by_first,factors,audit):
    end=len(word)
    stop=len(parts)
    valid=[tuple((j,i+len(parts[j])) for j in by_first[c] if word.startswith(parts[j],i))
           for i,c in enumerate(word)]
    if audit:
        @lru_cache(maxsize=None)
        def remaining(i,previous):
            if i==end:
                return np.full(3,rows[previous,stop])
            a=[rows[previous,j]*factors[j]*remaining(k,j) for j,k in valid[i]]
            return np.array([fsum(v[x] for v in a) for x in range(3)])
        vals=[start[j]*factors[j]*remaining(k,j) for j,k in valid[0]]
        out=np.array([fsum(v[x] for v in vals) for x in range(3)])
    else:
        tape=[defaultdict(lambda:np.zeros(3)) for _ in range(end+1)]
        for j,k in valid[0]:
            tape[k][j]+=start[j]*factors[j]
        for i in range(1,end):
            for previous,mass in tape[i].items():
                for j,k in valid[i]:
                    tape[k][j]+=mass*rows[previous,j]*factors[j]
        out=np.array([fsum(p[x]*rows[j,stop] for j,p in tape[end].items()) for x in range(3)])
    assert np.all(out>0.)
    return out


def score_model(logt,logp,start,transition,parts,stock,alphabet,audit,budget):
    background,widths=logp
    index={c:i for i,c in enumerate(alphabet)}
    prefix={c:tuple(j for j,p in enumerate(parts) if p.startswith(c)) for c in alphabet}
    assert np.max(np.abs(transition-transition[0]))<1e-14
    rows=transition[0]
    inner=[]
    for piece in parts:
        tape=[index[c] for c in piece]
        inner.append(fsum(logt[1,a,b,c]-logt[0,a,b,c] for a,b,c in zip(tape,tape[1:],tape[2:])))
    factors=np.exp2(np.column_stack((np.zeros(len(parts)),inner,-np.array(inner))))

    @lru_cache(maxsize=22000)
    def tilts(word):
        if np.all(factors[:,1]==1.):
            return (0.,0.)
        surface="".join(alphabet[j] for j in word)
        prior,inside,inverse=path_masses(surface,start,rows,parts,prefix,factors,audit)
        return log2(inside/prior),log2(inverse/prior)

    def weights(candidates):
        words=np.array(candidates,dtype=np.intp)
        width=words.shape[1]
        middle=words[:,2:-2]
        pos=widths.get(width)
        choice=background[middle] if pos is None else pos[np.arange(width-4)[None,:],middle]
        edges=logt[:,words[:,:-2],words[:,1:-1],words[:,2:]]
        if audit:
            choice,edges=choice[:,::-1],edges[:,:,::-1]
        short,long=edges.sum(axis=2)+choice.sum(axis=1)
        corrections=[]
        for i,word in enumerate(candidates):
            if i%128==0:
                budget()
            corrections.append(tilts(word))
        inside,inverse=np.array(corrections).T
        return np.column_stack((short,short+inside,long+inverse,long))

    @lru_cache(maxsize=12000)
    def partition(prefix_end,middle,suffix):
        n=inventory.permutations_count(middle)
        assert 1<=n<=MAX_ORDERS
        words=[prefix_end+order+suffix for order in inventory.multiset_orders(middle,audit)]
        assert len(words)==len(set(words))==n
        known=np.array([w in stock for w in words])
        raw=weights(words)
        result=[]
        for mask in (~known,known):
            selected=raw[mask]
            if not len(selected):
                result.append((0,None,False))
                continue
            top=selected.max(axis=0)
            probs=np.exp2(selected-top)
            norm=np.array([fsum(col) for col in probs.T]) if audit else probs.sum(axis=0)
            movable=np.ptp(selected[:,1]-selected[:,0])>1e-8
            result.append((len(selected),top+np.log2(norm),bool(movable)))
        assert sum(x[0] for x in result)==n
        return result

    def compare(word,middle,familiar):
        count,denom,active=partition(word[:2],middle,word[-2:])[familiar]
        assert count and familiar==(word in stock)
        values=weights([word])[0]-denom
        assert np.max(values)<1e-9
        if count==1:
            assert np.max(np.abs(values))<1e-9 and not active
            return count,(0.,)*4,active
        return count,tuple(min(0.,x) for x in values),active
    return compare


def fit(rows,audit,budget):
    alphabet,index=fixed.typed.ALPHABET,fixed.typed.INDEX
    stock={tuple(index[c] for c in r["word"]) for r in rows}
    keys,parts,fallback=grouped.fragment_inventory(rows,alphabet)
    assert len(keys)<=96
    grouped_index={key:i for i,key in enumerate(keys)}
    by_role=defaultdict(list)
    for r in rows:
        by_role[r["role"]].append(r)
    models={}
    for role, occurrences in sorted(by_role.items()):
        literal=[tuple(index[c] for c in r["word"]) for r in occurrences]
        unit_tape=[tuple(grouped_index[c] for c in r["units"]) for r in occurrences]
        _,literal_laws=grouped.transitions(literal,alphabet,audit)
        original,hybrid=inventory.factor.crossed(literal_laws,audit)
        typed=np.log2(np.stack((hybrid[0],original[1])))
        grouped_start, grouped_laws=grouped.transitions(unit_tape,parts,audit)
        position=inventory.position_fit(literal,len(alphabet),audit)
        models[role]=score_model(typed,position,grouped_start,grouped_laws[0],parts,stock,alphabet,audit,budget)
        budget()
    evidence=dict(stock_size=len(stock), role_counts={r:len(x) for r,x in by_role.items()},
                  units=len(parts),max_part_width=max(map(len,parts)),literal_fallback=sorted(fallback),
                  inventory_hash=sha256(encode(list(zip(keys,parts,strict=True)))).hexdigest())
    return models,stock,evidence


def group_record(rows, models, stock, budget):
    index = fixed.typed.INDEX
    counts = dict(short=0, invariant=0, capped=0, singleton=0, informative=0,
                  unfamiliar=0, familiar=0, without_free_i_e=0, active_unfamiliar=0)
    records = defaultdict(list)
    identity = sha256()
    for j, row in enumerate(rows):
        if j % 256 == 0:
            budget()
        word = row["word"]
        if len(word) < 6:
            counts["short"] += 1
            continue
        typed = tuple(index[c] for c in word)
        middle = tuple(sorted(typed[2:-2]))
        alternatives = inventory.permutations_count(middle)
        if alternatives == 1:
            counts["invariant"] += 1
            continue
        if alternatives > MAX_ORDERS:
            counts["capped"] += 1
            continue
        known = typed in stock
        n, scores, active = models[row["role"]](typed, middle, known)
        if n == 1:
            counts["singleton"] += 1
            continue
        panel = "FAMILIAR" if known else "UNFAMILIAR"
        simple = set(word[2:-2]).isdisjoint({"i", "e"})
        counts[panel.lower()] += 1
        counts["informative"] += 1
        records["FULL"].append(scores)
        records[panel].append(scores)
        if simple:
            counts["without_free_i_e"] += 1
            records["WITHOUT_FREE_I_E"].append(scores)
        if not known and active:
            counts["active_unfamiliar"] += 1
            records["ACTIVE_UNFAMILIAR"].append(scores)
        identity.update(encode([row["locus"],row["i"],row["role"],sha256(encode(word)).hexdigest(),
                                n, alternatives, known, simple]))
    keys = ("short", "invariant", "capped", "singleton", "informative")
    assert sum(counts[k] for k in keys) == len(rows)
    assert counts["familiar"]+counts["unfamiliar"] == counts["informative"]
    result = {p:dict(n=len(records[p]),sums=[fsum(z[j] for z in records[p]) for j in range(len(MODELS))])
              for p in PANELS}
    return dict(panels=result, counts=counts, all_words=len(rows), identity_sha256=identity.hexdigest())


def assess(book, panel, seed, audit):
    cells = {g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    slots, groups = sum(r["n"] for r in cells.values()), len(cells)
    nt, gt = PANELS[panel]
    supported = slots >= nt and groups >= gt
    tests = {}
    for j, (name, (plus, minus)) in enumerate(CONTRASTS.items()):
        values = {g:(r["sums"][plus]-r["sums"][minus])/r["n"] for g,r in cells.items()}
        tests[name] = memory.infer(values, seed+j, audit, MARGIN) if supported else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=slots, groups=groups, passes=supported), tests=tests)


def verdict(views):
    tests=[v["panels"]["UNFAMILIAR"]["tests"] for v in views.values()]
    cross_,inside_=(tuple(x[k]["status"] for x in tests) for k in ("ADD_CROSS","ADD_INSIDE"))
    if "UNASSESSABLE" in cross_:
        return "UNASSESSABLE"
    positive,equivalent=("POSITIVE",)*2,("EQUIVALENT",)*2
    if tuple(x["BOTH_OVER_BASE"]["status"] for x in tests)!=positive:
        return "OPEN_OR_MIXED"
    choices={(positive,positive):"BOTH_REGIONS_CONTRIBUTE",
             (positive,equivalent):"CROSS_BOUNDARY_CONTRIBUTION_ONLY_SUPPORTED",
             (equivalent,positive):"WITHIN_GROUP_CONTRIBUTION_ONLY_SUPPORTED"}
    return choices.get((cross_,inside_),"OPEN_OR_MIXED")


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
        views[v]=dict(panels={p:assess(book,p,2114000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)
def qualify():
    from itertools import permutations
    inventory.qualify()
    alphabet=("a","b")
    parts=("a","b","ab","aba","abb","aaa")
    data=[(0,2,3),(1,1,3),(4,4,2),(5,4,0),(3,2,0),(0,0,5),(1,1,3)]*18
    tape=[tuple(alphabet.index(c) for i in path for c in parts[i]) for path in data]
    middle=(0,0,1,1)
    outcomes=sorted({(0,1)+order+(0,1) for order in permutations(middle)})
    stock=set(outcomes[::2])
    pose=np.log2([.44,.56])
    for audit in (False,True):
        _,literal=grouped.transitions(tape,alphabet,audit)
        orig,hybrid=inventory.factor.crossed(literal,audit)
        typed=np.stack((hybrid[0],orig[1]))
        start,laws=grouped.transitions(data,parts,audit)
        conditional=score_model(np.log2(typed),(pose,{}),start,laws[0],parts,stock,alphabet,audit,lambda:None)
        baseline=inventory.class_model(np.log2(typed),(pose,{}),stock,audit,lambda:None)

        def parses(word,at=0,chosen=()):
            if at==len(word):
                yield chosen
            else:
                for j,p in enumerate(parts):
                    if word.startswith(p,at):
                        yield from parses(word,at+len(p),chosen+(j,))

        exact={}
        reachable=False
        for w in outcomes:
            paths=list(parses("".join(alphabet[j] for j in w)))
            assert len(paths)>1
            multipliers=[]
            for seq in paths:
                prior=start[seq[0]]
                previous=len(parts)
                for a,b in zip(seq,seq[1:]+(len(parts),)):
                    prior*=laws[0,previous,a,b]
                    previous=a
                within=1.
                for j in seq:
                    letters=tuple(alphabet.index(c) for c in parts[j])
                    for a,b,c in zip(letters,letters[1:],letters[2:]):
                        within*=typed[1,a,b,c]/typed[0,a,b,c]
                multipliers.append((prior,within))
            normal=fsum(p for p,_ in multipliers)
            tilt_in=fsum(p*r for p,r in multipliers)/normal
            tilt_inverse=fsum(p/r for p,r in multipliers)/normal
            short,long=(2.**fsum(pose[c] for c in w[2:-2]))*fixed.path_mass(
                "".join(alphabet[j] for j in w),typed,dict(zip(alphabet,range(2),strict=True)),audit)
            exact[w]=np.array([short,short*tilt_in,long*tilt_inverse,long])
            reachable|=abs(tilt_in-1.)>1e-5
        assert reachable
        for w in outcomes:
            familiar=w in stock
            selected=[x for x in outcomes if (x in stock)==familiar]
            n, scores, active=conditional(w,middle,familiar)
            n0,pred=baseline(w,middle,familiar)
            assert n==n0==len(selected)
            expected=exact[w]/np.sum([exact[u] for u in selected],axis=0)
            assert np.max(np.abs(np.exp2(scores)-expected))<1e-13
            assert abs(scores[0]-pred[2])<1e-12 and abs(scores[3]-pred[3])<1e-12
        sides={"ADD_CROSS":dict(status="POSITIVE"),"ADD_INSIDE":dict(status="EQUIVALENT"),
               "BOTH_OVER_BASE":dict(status="POSITIVE")}
        assert verdict({v:dict(panels={"UNFAMILIAR":dict(tests=sides)}) for v in VIEWS})==(
            "CROSS_BOUNDARY_CONTRIBUTION_ONLY_SUPPORTED")

        plain_parts=("a","b")
        plain_start,plain_law=grouped.transitions(tape,plain_parts,audit)
        no_internal=score_model(np.log2(typed),(pose,{}),plain_start,plain_law[0],plain_parts,stock,
                                alphabet,audit,lambda:None)
        for w in outcomes:
            n, scores, active=no_internal(w,middle,w in stock)
            assert n>1 and not active and scores[0]==scores[1] and scores[2]==scores[3]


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


def owned_records():
    triples={"ooo":"W1","bbb":"W2","bbd":"W3","eer":"W4","eee":"W5","iin":"W6"}
    pairs={"da":"Z1","ai":"Z2","ee":"Z3","ol":"Z4","ch":"Z5","in":"Z6",
           "ab":"Z7","ra":"Z8","dy":"Z9"}
    singles=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in grouped.owned_records():
        spans=[]
        for word in row["tokens"]:
            source=[]
            pos=0
            while pos<len(word):
                entry=triples.get(word[pos:pos+3]) or pairs.get(word[pos:pos+2])
                width=3 if entry and entry.startswith("W") else 2 if entry else 1
                source.append(dict(start=pos,end=pos+width,code=entry or singles[word[pos]],rule_line=1))
                pos+=width
            spans.append(source)
        yield row|dict(spans=spans,units=[[z["code"] for z in source] for source in spans]),split,folds


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("FULL","UNFAMILIAR","ACTIVE_UNFAMILIAR"))
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact same fully short and long literal laws",
                     "independent weighted latent path sums and well-defined inside/cross masks",
                     "full invented distinct physical fit/assessment groups"]))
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
