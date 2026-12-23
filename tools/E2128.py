"""Prove or refute additive minimum covers for finite attested word stocks."""
from collections import defaultdict, Counter
from collections import deque
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2119 as cuts, E2124 as fragments

fixed, grouped, memory = cuts.fixed, cuts.grouped, cuts.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
OUT = "results/E2128"
REG = "data/metadata/E2128_registration.json"
PROTOCOL = "experiments/E2128_STOCK_FRAGMENT_ADDITIVITY_PROTOCOL.md"
CODE = "tools/E2128.py"
STOCKS = ("HELD_INTERIOR", "FITTING_INTERIOR")


def digest(value):
    return sha256(encode(value)).hexdigest()


def calculate_graph(words, model, audit, budget):
    dictionary, prefix, backward = model
    pieces = sorted(p for group in dictionary.values() for p in group if len(p)>1)
    states = sorted({""}|{p[i:] for p in pieces for i in range(1,len(p))})
    exits = defaultdict(set)
    for p in pieces:
        for i in range(1,len(p)):
            exits[p[:i]].add(p[i:])
    graph = {s:{} for s in states}

    @lru_cache(maxsize=12000)
    def continuations(text):
        lengths=prefix(text)
        options={"":lengths[-1]}
        if audit:
            for piece in pieces:
                lim=min(len(text),len(piece)-1)
                for width in range(1,lim+1):
                    if text.endswith(piece[:width]):
                        residue=piece[width:]
                        cost=lengths[len(text)-width]+1
                        options[residue]=min(options.get(residue,cost),cost)
        else:
            for start in range(len(text)):
                for residue in exits.get(text[start:],()):
                    cost=lengths[start]+1
                    options[residue]=min(options.get(residue,cost),cost)
        return options

    for i,word in enumerate(words):
        if i%128==0:
            budget()
        ordinary=prefix(word)[-1]
        for state in states:
            if word.startswith(state):
                options=continuations(word[len(state):])
            elif state.startswith(word):
                options={state[len(word):]:0}
            else:
                continue
            for after,count in options.items():
                gain=ordinary-count
                prior=graph[state].get(after)
                if prior is None or gain>prior[0]:
                    graph[state][after]=(gain,word)
    assert graph[""][""][0]==0
    return graph,pieces


def reach(origin, graph):
    visited={origin}
    queue=deque([origin])
    while queue:
        for state in graph[queue.popleft()]:
            if state not in visited:
                visited.add(state)
                queue.append(state)
    return visited


def return_path(start, graph):
    queue=deque([(start,[])])
    checked={start}
    while queue:
        state,path=queue.popleft()
        if state=="":
            return path
        for out,(gain,word) in sorted(graph[state].items()):
            if out not in checked:
                checked.add(out)
                queue.append((out,[*path,(state,out,gain,word)]))
    raise AssertionError("Retained state cannot return")


def decide_graph(all_graph,budget):
    reverse={s:{} for s in all_graph}
    for a,edges in all_graph.items():
        for b in edges:
            reverse[b][a]=True
    usable=reach("",all_graph)&reach("",reverse)
    graph={a:{b:t for b,t in sorted(all_graph[a].items()) if b in usable} for a in sorted(usable)}
    weights={"":(0,[])}
    for _ in range(len(graph)):
        budget()
        expanded=weights.copy()
        changed=[]
        for a,(level,path) in weights.items():
            for b,(gain,word) in graph[a].items():
                score=level+gain
                if b not in expanded or score>expanded[b][0]:
                    expanded[b]=(score,[*path,(a,b,gain,word)])
                    changed.append(b)
        if expanded[""][0]>0:
            return graph,None,expanded[""][1]
        if not changed:
            integers={a:f[0] for a,f in expanded.items()}
            assert integers.keys()==graph.keys() and integers[""]==0
            assert all(integers[b]-integers[a]>=v for a,t in graph.items() for b,(v,_) in t.items())
            return graph,integers,None
        weights=expanded
    for last in sorted(set(changed)):
        _,path=weights[last]
        states=["",*[e[1] for e in path]]
        for j,state in enumerate(states):
            for k in range(j+1,len(states)):
                if states[k]!=state:
                    continue
                cycle=path[j:k]
                cycle_gain=sum(x[2] for x in cycle)
                if cycle_gain<=0:
                    continue
                beginning=path[:j]
                ending=return_path(state,graph)
                fixed=sum(x[2] for x in beginning)+sum(x[2] for x in ending)
                copies=max(1,1+(-fixed)//cycle_gain)
                result=[*beginning,*(cycle*copies),*ending]
                assert sum(x[2] for x in result)>0
                return graph,None,result
    raise AssertionError("Strict improvement without a positive cycle")


def pairs(words,pieces,model,audit,budget):
    _,prefix,backward=model
    length=max(map(len,pieces),default=1)-1
    left,right=defaultdict(list),defaultdict(list)
    for i,word in enumerate(words):
        p,q=prefix(word),backward(word)
        n=len(word)
        assert p[-1]==q[-1]
        for k in range(1,min(length,n)+1):
            left[word[-k:]].append((i,p[-1]-p[n-k]))
            right[word[:k]].append((i,q[-1]-q[n-k]))
    crossings=[0]*len(words)
    deficits=[0]*len(words)
    options=0
    for f in pieces:
        budget()
        for k in range(1,len(f)):
            a,b=left.get(f[:k],()),right.get(f[k:],())
            if not a or not b:
                continue
            options+=1
            mask=sum(1<<i for i,_ in b)
            ordered=defaultdict(list)
            for i,gain in a:
                ordered[gain].append(i)
            bins=defaultdict(int)
            for i,gain in b:
                bins[gain] |= 1<<i
            for gain,holders in ordered.items():
                dangerous=0
                if audit:
                    dangerous=sum(1<<i for i,p in b if gain+p>=2)
                else:
                    for p,block in bins.items():
                        if gain+p>=2:
                            dangerous|=block
                for idx in holders:
                    crossings[idx]|=mask
                    deficits[idx]|=dangerous
    assert all(d&c==d for c,d in zip(crossings,deficits,strict=True))
    size=sum(bits.bit_count() for bits in deficits)
    witness=None
    if size:
        i=next(j for j,bits in enumerate(deficits) if bits)
        b=deficits[i]
        j=(b&-b).bit_length()-1
        a,z=words[i],words[j]
        difference=prefix(a)[-1]+prefix(z)[-1]-prefix(a+z)[-1]
        assert difference>0
        witness=dict(words=[digest(a),digest(z)],extra=difference)
    width=(len(words)+7)//8
    assert len(words)>0
    return dict(types=len(words),possible_pairs=len(words)**2,positive_pairs=size,
                crossing_pairs=sum(n.bit_count() for n in crossings),fragment_splits_with_a_pair=options,
                positive_sha256=sha256(b"".join(m.to_bytes(width,"little") for m in deficits)).hexdigest(),
                example=witness),deficits


def check_stock(words,model,audit,budget):
    graph,palette=calculate_graph(words,model,audit,budget)
    admissible,potential,path=decide_graph(graph,budget)
    ids={s:digest(s) for s in admissible}
    edges=[[ids[a],ids[b],g,digest(w)] for a,t in admissible.items() for b,(g,w) in t.items()]
    proof=dict(states=len(admissible),edges=edges,root=ids[""],status="UNIVERSAL" if path is None else "COUNTEREXAMPLE")
    _,prefix,_=model
    if path is None:
        proof["potentials"]={ids[s]:x for s,x in potential.items()}
        assert proof["potentials"][proof["root"]]==0
    else:
        assert path[0][0]==path[-1][1]==""
        assert all(a[1]==b[0] for a,b in zip(path,path[1:]))
        measure=sum(t[2] for t in path)
        wording=[t[3] for t in path]
        tape="".join(wording)
        uncovered=sum(prefix(w)[-1] for w in wording)-prefix(tape)[-1]
        assert uncovered>=measure>0
        proof.update(path=[[ids[a],ids[b],g,digest(w)] for a,b,g,w in path],
                     path_gain=measure,path_extra=uncovered,path_words=len(path),path_signs=len(tape))
    pair,flags=pairs(words,palette,model,audit,budget)
    assert not pair["positive_pairs"] or path is not None
    return dict(certificate=proof,pairs=pair,stock_sha256=digest(words)),flags


def original_counts(rows,words,flags):
    items={w:i for i,w in enumerate(words)}
    lines=defaultdict(list)
    for r in rows:
        lines[r["locus"]].append(r)
    result=Counter()
    for records in lines.values():
        records.sort(key=lambda r:r["i"])
        for a,b in zip(records,records[1:]):
            if (a["role"],b["role"])!=("INTERIOR","INTERIOR"):
                continue
            assert b["i"]==a["i"]+1 and a["group"]==b["group"]
            result["actual_interiors"]+=1
            result["actual_deficient"]+=int(bool((flags[items[a["word"]]]>>items[b["word"]])&1))
    return dict(actual_interiors=result["actual_interiors"],actual_deficient=result["actual_deficient"])


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    published=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        records=published[v]
        assert len(records)==(5000,12676)[vi]
        groups={r["group"] for r in records}
        studies={}
        for h in range(5):
            trained=[r for r in records if r["fold"]!=h]
            query=[r for r in records if r["fold"]==h]
            train={r["group"] for r in trained}
            held={r["group"] for r in query}
            assert train and held and not train&held and train|held==groups
            assert all(folds[g]==h for g in held)
            model,evidence=fragments.fit(trained,audit)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            scopes={}
            for stock,material in zip(STOCKS,(query,trained),strict=True):
                words=sorted({r["word"] for r in material if r["role"]=="INTERIOR"})
                panel,flags=check_stock(words,model,audit,budget)
                if stock=="HELD_INTERIOR":
                    panel.update(original_counts(query,words,flags))
                scopes[stock]=panel
                checkpoint(dict(stage="STOCK_COMPLETE",view=v,scope=stock,fold=h,types=len(words)))
            studies[str(h)]=dict(train=sorted(train),held=sorted(held),fit=evidence,scopes=scopes,
                                 train_slots=len(trained),held_slots=len(query))
        views[v]=dict(fits=studies,full_words=len(records),physical_groups=len(groups))
    tests=[f["scopes"]["HELD_INTERIOR"]["certificate"]["status"]
           for v in views.values() for f in v["fits"].values()]
    outcome="ALL_HELD_STOCKS_ADDITIVE" if all(x=="UNIVERSAL" for x in tests) else "HELD_STOCK_COUNTEREXAMPLE"
    return dict(outcome=outcome,views=views,source_policy_counts=policy,protected_access=False)


def known_model(parts,letters):
    from tools.E2121 import assemble,buckets
    first=buckets(set(parts)|set(letters))
    reverse=buckets(p[::-1] for p in set(parts)|set(letters))
    return first,lambda w:assemble(w,first),lambda w:assemble(w[::-1],reverse)


def qualify():
    from itertools import product
    for parts,words,want_two,want_general in (
            ({"ab","ba"},["ab","ba"],False,False),
            ({"ab"},["a","b"],True,True),
            ({"abc"},["a","b","c"],False,True),
            ({"ab","xa","by"},["ab","x","y"],False,True)):
        model=known_model(parts,set("".join(words)))
        outputs=[check_stock(words,model,route,lambda:None)[0] for route in (False,True)]
        assert outputs[0]==outputs[1]
        proof=outputs[0]["certificate"]
        assert (proof["status"]=="COUNTEREXAMPLE")==want_general
        complete=model[1]
        brute=sum(complete(a)[-1]+complete(b)[-1]>complete(a+b)[-1] for a,b in product(words,repeat=2))
        assert brute==outputs[0]["pairs"]["positive_pairs"] and bool(brute)==want_two
        if not want_general:
            for n in range(1,5):
                for x in product(words,repeat=n):
                    assert sum(complete(w)[-1] for w in x)==complete("".join(x))[-1]
    _,potential,witness=decide_graph({"":{"":(0,"n"),"a":(-3,"x")},"a":{"a":(1,"y"),"":(-1,"z")}},lambda:None)
    assert potential is None and witness[0][0]==witness[-1][1]==""
    assert sum(t[2] for t in witness)>0 and len(witness)>4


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
        assert all(len(v["fits"])==5 for v in result["views"].values())
        assert all(all(len(r["scopes"])==2 for r in v["fits"].values()) for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["finite word-stock residue graph and exact potential proof",
                     "independent proper-prefix and suffix expansion with exact pair census",
                     "two-word and longer-only counterexamples, positive cycles and full invented routes"]))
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
