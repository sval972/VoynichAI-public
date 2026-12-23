"""Compare literal and latent grouped histories on the same exact sign inventories."""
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
OUT = "results/E2113"
REG = "data/metadata/E2113_registration.json"
PROTOCOL = "experiments/E2113_GROUPED_LITERAL_INVENTORY_PROTOCOL.md"
CODE = "tools/E2113.py"
PANELS = inventory.PANELS
MODELS = ("TYPED1", "TYPED2", "GROUP1", "GROUP2")
CONTRASTS = {"GROUP1_OVER_TYPED2":(2,1), "GROUP2_OVER_GROUP1":(3,2),
             "GROUP2_OVER_TYPED2":(3,1), "TYPED2_OVER_TYPED1":(1,0)}
MAX_ORDERS = inventory.MAX_ORDERS


def score_model(logt, logp, start, groups, parts, stock, alphabet, audit, budget):
    background,widths = logp
    prefixes = {c:tuple(j for j,p in enumerate(parts) if p.startswith(c)) for c in alphabet}

    @lru_cache(maxsize=22000)
    def group_weight(word):
        surface = "".join(alphabet[j] for j in word)
        weights, _ = grouped.surface(surface,start,groups,parts,prefixes,audit)
        return log2(weights[0]),log2(weights[1])

    def weights(candidates):
        words = np.array(candidates,dtype=np.intp)
        width = words.shape[1]
        middle = words[:,2:-2]
        pos = widths.get(width)
        position = background[middle] if pos is None else pos[np.arange(width-4)[None,:],middle]
        edges = logt[:,words[:,:-2],words[:,1:-1],words[:,2:]]
        if audit:
            position,edges = position[:,::-1],edges[:,:,::-1]
        grouped_bits = []
        for i,word in enumerate(candidates):
            if i%128==0:
                budget()
            grouped_bits.append(group_weight(word))
        common = position.sum(axis=1)[:,None]
        return np.concatenate((edges.sum(axis=2).T,np.array(grouped_bits)),axis=1)+common

    @lru_cache(maxsize=12000)
    def partition(prefix,middle,suffix):
        n = inventory.permutations_count(middle)
        assert 1<=n<=MAX_ORDERS
        words = [prefix+order+suffix for order in inventory.multiset_orders(middle,audit)]
        assert len(words)==len(set(words))==n
        known = np.array([w in stock for w in words])
        raw = weights(words)
        result=[]
        for mask in (~known,known):
            selected = raw[mask]
            if not len(selected):
                result.append((0,None))
                continue
            top = selected.max(axis=0)
            probs = np.exp2(selected-top)
            norm = np.array([fsum(col) for col in probs.T]) if audit else probs.sum(axis=0)
            result.append((len(selected),top+np.log2(norm)))
        assert sum(row[0] for row in result)==n
        return result

    def compare(word,middle,familiar):
        count,denom = partition(word[:2],middle,word[-2:])[familiar]
        assert count and familiar==(word in stock)
        values=weights([word])[0]-denom
        assert np.max(values)<1e-9
        if count==1:
            assert np.max(np.abs(values))<1e-9
            return count,(0.,)*4
        return count,tuple(min(0.,x) for x in values)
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
        models[role]=score_model(typed,position,grouped_start,grouped_laws,parts,stock,alphabet,audit,budget)
        budget()
    evidence=dict(stock_size=len(stock), role_counts={r:len(x) for r,x in by_role.items()},
                  units=len(parts),max_part_width=max(map(len,parts)),literal_fallback=sorted(fallback),
                  inventory_hash=sha256(encode(list(zip(keys,parts,strict=True)))).hexdigest())
    return models,stock,evidence


group_record = inventory.group_record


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
    seen=tuple(v["panels"]["UNFAMILIAR"]["tests"]["GROUP1_OVER_TYPED2"]["status"] for v in views.values())
    if "UNASSESSABLE" in seen:
        return "UNASSESSABLE"
    outcomes={"POSITIVE":"ONE_GROUP_CONTEXT_FAVORED","NEGATIVE":"LITERAL_TWO_CONTEXT_FAVORED",
              "EQUIVALENT":"PRACTICAL_PARITY"}
    return outcomes.get(seen[0],"OPEN_OR_MIXED") if seen[0]==seen[1] else "OPEN_OR_MIXED"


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
        views[v]=dict(panels={p:assess(book,p,2113000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)
def qualify():
    from itertools import permutations

    inventory.qualify()
    alphabet = ("a","b")
    parts = ("a","b","aa","ab","ba")
    data = [(0,1,0,3),(2,4,4),(3,3,1,0),(2,1,0,4),(1,2,2,2),(1,1,3,3)]*20
    literal = [tuple(alphabet.index(c) for p in path for c in parts[p]) for path in data]
    middle=(0,0,1,1)
    words=sorted({(0,1)+q+(0,1) for q in permutations(middle)})
    stock=set(words[::2])
    background=np.array([.58,.42])
    for audit in (False,True):
        _, literal_laws=grouped.transitions(literal,alphabet,audit)
        original,hybrid=inventory.factor.crossed(literal_laws,audit)
        typed=np.stack((hybrid[0],original[1]))
        start,tables=grouped.transitions(data,parts,audit)
        score=score_model(np.log2(typed),(np.log2(background),{}),start,tables,parts,stock,
                          alphabet,audit,lambda: None)

        def paths(s, offset=0, previous=()):
            if offset==len(s):
                yield previous
            else:
                for j,part in enumerate(parts):
                    if s.startswith(part,offset):
                        yield from paths(s,offset+len(part),previous+(j,))

        direct={}
        for w in words:
            typed_mass=np.ones(2)
            for a,b,c in zip(w,w[1:],w[2:]):
                typed_mass*=typed[:,a,b,c]
            grouped_mass=[]
            for seq in paths("".join(alphabet[j] for j in w)):
                weight=np.array([start[seq[0]]]*2)
                tape=(len(parts),*seq,len(parts))
                for a,b,c in zip(tape,tape[1:],tape[2:]):
                    weight*=tables[:,a,b,c]
                grouped_mass.append(weight)
            assert len(grouped_mass)>1
            common=float(np.prod([background[c] for c in w[2:-2]]))
            direct[w]=np.concatenate((typed_mass,np.sum(grouped_mass,axis=0)))*common
        for w in words:
            familiar=w in stock
            subset=[v for v in words if (v in stock)==familiar]
            n,reported=score(w,middle,familiar)
            expected=direct[w]/np.sum([direct[u] for u in subset],axis=0)
            assert n==len(subset)==3 and np.max(np.abs(np.exp2(reported)-expected))<1e-13
        assert assess({},"UNFAMILIAR",2113000,audit)["tests"]["GROUP1_OVER_TYPED2"]["status"]=="UNASSESSABLE"
    for status,outcome in (("POSITIVE","ONE_GROUP_CONTEXT_FAVORED"),("NEGATIVE","LITERAL_TWO_CONTEXT_FAVORED"),
                           ("EQUIVALENT","PRACTICAL_PARITY")):
        simple={v:dict(panels={"UNFAMILIAR":dict(tests={"GROUP1_OVER_TYPED2":dict(status=status)})})
                for v in VIEWS}
        assert verdict(simple)==outcome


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
                 complete=receipt, checks=["same exact inventory and positional law across literal and latent grouped sides",
                     "independent latent paths and exact unique literal normalizers",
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
