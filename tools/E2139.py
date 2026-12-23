"""Learn width-matched fragments from training spaces and test two held observables."""
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import accumulate
from fractions import Fraction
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
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2132 as parent, E2136 as dictionaries, E2138 as boundaries

grouped, category = parent.grouped, parent.category

spelling = grouped.spelling
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
reference = grouped.reference
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2139"
REG = "data/metadata/E2139_registration.json"
PROTOCOL = "experiments/E2139_BOUNDARY_AWARE_DICTIONARY_PROTOCOL.md"
CODE = "tools/E2139.py"
HARD_SECONDS = 240
MODELS = ("FREQ", "AWARE", "DOC", "TYPED2", "CAL_CLOCK")
PANELS = category.PANELS
CONTRASTS = ((1,2), (1,4), (1,0), (2,0), (2,4), (0,4), (2,3), (1,3))
MASK_PANELS={"FULL":(300,20),"MATCHED_PRUNING":(100,15)}
METHODS=("frequency","aware","documented")
MASK_FIELDS=("pruned","lost","violations","excess","joint_only")


def training_lines(rows):
    grouped_rows=defaultdict(list)
    for r in rows:
        grouped_rows[r["locus"]].append((r["i"],r["word"]))
    result=[]
    for _,items in sorted(grouped_rows.items()):
        records=sorted(items)
        assert [i for i,_ in records]==list(range(1,len(records)+1))
        result.append(tuple(w for _,w in records))
    assert sum(map(len,result))==len(rows)
    return result


def crossing_counts(lines,widths,audit,budget):
    internal={n:Counter() for n in widths}
    crossing={n:Counter() for n in widths}
    for j,words in enumerate(lines):
        if j%128==0:
            budget()
        tape="".join(words)
        if audit:
            owner=[i for i,w in enumerate(words) for _ in w]
            for n in widths:
                for start in range(len(tape)-n+1):
                    dest=start+n
                    where=internal if owner[start]==owner[dest-1] else crossing
                    where[n][tape[start:dest]]+=1
        else:
            cuts=list(accumulate(map(len,words[:-1])))
            for n in widths:
                for w in words:
                    for i in range(len(w)-n+1):
                        internal[n][w[i:i+n]]+=1
                for i in range(len(tape)-n+1):
                    k=bisect_right(cuts,i)
                    if k<len(cuts) and cuts[k]<i+n:
                        crossing[n][tape[i:i+n]]+=1
    for n in widths:
        assert internal[n].total()+crossing[n].total()==sum(max(0,sum(map(len,w))-n+1) for w in lines)
    return internal,crossing


def ranked_aware(lines,doc,freq,audit,budget):
    profile=Counter(map(len,doc))
    widths=tuple(sorted(n for n in profile if n>1))
    internal,crossing=crossing_counts(lines,widths,audit,budget)
    chosen={w for w in doc if len(w)==1}
    ranked=[]
    for n in widths:
        inside,across=internal[n],crossing[n]
        best=sorted(inside,key=lambda s:(Fraction(across[s],inside[s]+across[s]),-inside[s],s))
        assert len(best)>=profile[n]
        slice_=best[:profile[n]]
        chosen.update(slice_)
        ranked.extend([w,inside[w],across[w]] for w in slice_)
        implied=sorted(inside,key=lambda s:(-inside[s],s))[:profile[n]]
        assert set(implied)=={w for w in freq if len(w)==n}
    aware=tuple(sorted(chosen))
    assert profile==Counter(map(len,aware))==Counter(map(len,freq))
    common=len(set(aware)&set(freq))
    info=dict(replaced_frequency=len(aware)-common,common_documented=len(set(aware)&set(doc)),
              chosen_zero_crossings=sum(row[2]==0 for row in ranked),
              whole_training_lines=len(lines),ranked_selected_sha256=sha256(encode(ranked)).hexdigest(),
              aware_sha256=sha256(encode(aware)).hexdigest(),
              widths={str(n):[internal[n].total(),crossing[n].total()] for n in widths},
              passes=aware!=freq)
    return aware,info


def fit_parses(rows,parts,audit,budget):
    prefixes=tuple(dictionaries.prefix_index(p,grouped.ALPHABET) for p in parts)
    fitting=defaultdict(lambda:[[],[],[]])
    units=Counter()
    identity=sha256()

    @lru_cache(maxsize=20000)
    def parse(w):
        return tuple(dictionaries.shortest(w,v,q,audit) for v,q in zip(parts,prefixes,strict=True))

    for i,r in enumerate(rows):
        if i%256==0:
            budget()
        paths=parse(r["word"])
        for name,lane,tape in zip(METHODS,fitting[r["role"]],paths,strict=True):
            lane.append(tape)
            units[name]+=len(tape)
        identity.update(encode([r["locus"],r["i"],paths]))
    return fitting,prefixes,dict(fitting_units=dict(units),parse_hash=identity.hexdigest())


def fitted_laws(build, prepared, cap, audit, budget):
    typed, stock, typed_novel, typed_info = spelling.fitted_laws(build, cap, audit, budget)
    parts=prepared
    seqs, prefixes, parse_info=fit_parses(build,parts,audit,budget)
    all_widths, params={}, {}
    for role in typed_info["widths"]:
        lanes=seqs[role]
        widths, fits=[], []
        for paths, atoms in zip(lanes,parts,strict=True):
            start, law=grouped.transitions(paths,atoms,audit)
            widths.append(grouped.output_width(start,law[1],atoms,cap,audit).tolist())
            fits.append((start,np.stack((law[1],law[1]))))
        all_widths[role]=widths
        params[role]=fits
        budget()

    @lru_cache(maxsize=20000)
    def raw_bits(word, role):
        raw=[]
        for (start,law),atoms,index in zip(params[role],parts,prefixes,strict=True):
            (m,check),_=grouped.surface(word,start,law,atoms,index,audit)
            assert m==check
            raw.append(m)
        n = len(word)
        common = log2(typed_info["widths"][role][2][n])
        group_bits = tuple(common + log2(p / widths[n])
                           for p, widths in zip(raw, all_widths[role], strict=True))
        _, longer, clock = typed(word, role)
        assert max(*group_bits, longer, clock) <= common + 1e-9
        return (*group_bits, longer, clock)

    by_width = defaultdict(list)
    for word in sorted(stock):
        by_width[len(word)].append(word)
    assert max(by_width) <= cap
    known, common_novel = {}, {}
    for role, widths in typed_info["widths"].items():
        total = widths[2]
        cells = known[role] = [(0.,)*len(MODELS)]
        for n in range(1, cap + 1):
            strings = by_width[n]
            rows = [raw_bits(word, role) for word in strings]
            if audit:
                seen = [fsum(2.**r[i] for r in rows) / total[n] for i in range(len(MODELS))]
            else:
                width_log = log2(total[n])
                seen = [fsum(2.**(r[i] - width_log) for r in rows) for i in range(len(MODELS))]
            cells.append(category.category_fractions(seen, len(grouped.ALPHABET)**n, len(strings)))
        new = 1. - fsum(p[-1]*w for p, w in zip(cells, total, strict=True))
        assert 0. < new < 1. and abs(new - typed_novel[role][2]) < 1e-10
        common_novel[role] = new
        budget()

    @lru_cache(maxsize=20000)
    def predict(word, role):
        raw = raw_bits(word, role)
        n = len(word)
        unfamiliar = word not in stock
        width_log = log2(typed_info["widths"][role][2][n])
        scores, move = parent.equalize(raw, known[role][n], unfamiliar, width_log)
        return scores, int(unfamiliar), raw[1] - raw[0], move

    meta = dict(group_widths=all_widths, common_widths={r:w[2] for r,w in typed_info["widths"].items()},
                known_fraction=known, common_novel=common_novel,
                stock_hash=sha256(encode(sorted(stock))).hexdigest(), parsing=parse_info,
                stock_sizes={str(n):len(by_width[n]) for n in range(1,cap+1)})
    return predict, common_novel, meta


def assess(book, panel, seed, audit):
    def keep(row):
        if panel == "novel":
            return row[1] == 1
        if panel == "familiar":
            return row[1] == 0
        return panel != "repeats" or row[4] is not None

    data = {g: [r for r in rows if keep(r)] for g, rows in book.items()}
    data = {g: rows for g, rows in data.items() if rows}
    slots, groups = sum(map(len, data.values())), len(data)
    s, g = PANELS[panel]
    ok = slots >= s and groups >= g
    if panel == "novelty":
        keys = [("COMMON", lambda row: row[1] - row[3])]
        margin = Fraction(5, 100)
    elif panel == "repeats":
        keys = [(m, lambda row, i=i: row[4] - row[5][i]) for i, m in enumerate(MODELS)]
        margin = Fraction(5, 1000)
    else:
        keys = [(MODELS[i] + "_OVER_" + MODELS[j], lambda row, i=i, j=j: row[2][i] - row[2][j])
                for i, j in CONTRASTS]
        keys += [("RAW_AWARE_OVER_FREQ", lambda row: row[6]),
                 ("ALLOCATION_AWARE_OVER_FREQ", lambda row: row[7])]
        margin = reference.MARGIN
    tests = {}
    for i, (m, metric) in enumerate(keys):
        tests[m] = dict(status="UNASSESSABLE")
        if ok:
            sums = {}
            for g, rows in data.items():
                delta = Fraction(str(fsum(map(metric, rows)))) / len(rows)
                sums[g] = [delta - reference.EPS, delta + reference.EPS]
            tests[m] = spelling.estimate(sums, seed + i, audit, margin)
    return dict(support=dict(slots=slots, groups=groups, passes=ok), tests=tests)


def measure_masks(rows,indices,audit,budget):
    by_line=defaultdict(list)
    for r in rows:
        by_line[r["locus"]].append((r["i"],r["word"]))
    output=[]
    panels={p:Counter() for p in MASK_PANELS}
    for line,items in sorted(by_line.items()):
        budget()
        order=sorted(items)
        assert [i for i,_ in order]==list(range(1,len(order)+1))
        words=tuple(w for _,w in order)
        cuts=list(accumulate(map(len,words[:-1])))
        width=sum(map(len,words))
        measurements={key:boundaries.cover_result(words,z,audit)
                      for key,z in zip(METHODS,indices,strict=True)}
        output.append(dict(locus=line,cuts=cuts,length=width,models=measurements))
        if not cuts:
            assert all(a["extra"]==0 for a in measurements.values())
            continue
        counts=Counter(n=1,genuine=len(cuts),possible=width-1)
        for name,a in measurements.items():
            counts[name+"_pruned"]=len(a["pruned"])
            counts[name+"_lost"]=len(a["recorded_lost"])
            counts[name+"_violations"]=int(a["extra"]>0)
            counts[name+"_excess"]=a["extra"]
            counts[name+"_joint_only"]=int(a["extra"]>0 and not a["recorded_lost"])
        panels["FULL"].update(counts)
        if counts["aware_pruned"]==counts["frequency_pruned"]:
            panels["MATCHED_PRUNING"].update(counts)
    keys=("n","possible","genuine",*(n+"_"+f for n in METHODS for f in MASK_FIELDS))
    return dict(lines=output,fingerprint=sha256(encode(output)).hexdigest(),
                panels={p:{k:c[k] for k in keys} for p,c in panels.items()})


def assess_masks(book,panel,seed,audit):
    data={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    fields=("n","possible","genuine",*(n+"_"+f for n in METHODS for f in MASK_FIELDS))
    counts={k:sum(r[k] for r in data.values()) for k in fields}
    n,g=counts["n"],len(data)
    needed,groups=MASK_PANELS[panel]
    support=dict(slots=n,groups=g,passes=n>=needed and g>=groups)
    result=dict(support=support,counts=counts,test=dict(status="UNASSESSABLE"))
    if support["passes"]:
        gain={k:(r["frequency_violations"]-r["aware_violations"])/r["n"] for k,r in data.items()}
        result["test"]=boundaries.memory.infer(gain,seed,audit,.01)
        rates=[Fraction(r["aware_pruned"],r["possible"]) for r in data.values()]
        total=sum(rates)
        center=total/g
        deleted=sorted((total-x)/(g-1) for x in rates)
        result["aware_pruning"]=dict(point=float(center),deletion=[float(deleted[0]),float(deleted[-1])],
                                      passes=min(center,deleted[0])>=Fraction(1,10))
    return result


def verdict(views):
    if any(not f["aware"]["passes"] for v in views.values() for f in v["fits"].values()):
        return "UNASSESSABLE_DICTIONARY_IDENTITY"
    masks=[v["masks"]["FULL"] for v in views.values()]
    word=[v["spelling"][panel]["tests"] for v in views.values() for panel in ("full","novel")]
    test=[t[k]["status"] for t in word for k in ("AWARE_OVER_DOC","AWARE_OVER_CAL_CLOCK")]
    if "UNASSESSABLE" in test or any(not m["support"]["passes"] for m in masks):
        return "UNASSESSABLE"
    improved=all(m["test"]["status"]=="POSITIVE" for m in masks)
    preserved=all(m["counts"]["aware_violations"]==0 and m["aware_pruning"]["passes"] for m in masks)
    if improved and preserved:
        adequate=all(t["AWARE_OVER_CAL_CLOCK"]["status"]=="POSITIVE" and
                     t["AWARE_OVER_DOC"]["status"] in ("POSITIVE","EQUIVALENT") for t in word)
        if adequate:
            return "BOUNDARY_LABELS_SUPPORT_JOINT_ADEQUACY"
        return "BOUNDARY_GAIN_SPELLING_TRADEOFF" if "NEGATIVE" in test else "BOUNDARY_GAIN_SPELLING_OPEN"
    if improved:
        return "PARTIAL_BOUNDARY_IMPROVEMENT"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    records=grouped.input_rows(raw,entries,audit,budget)
    views,plans={},{}
    for vi,view in enumerate(VIEWS):
        rows=records[view]
        assert len(rows)==(5000,12676)[vi]
        cap=max(len(r["word"]) for r in rows)
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        ledger,plan={},{}
        for fold in range(5):
            build=[r for r in rows if r["fold"]!=fold]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==fold}
            assert train and held and not train&held and train|held==set(groups)
            (freq,doc),info=dictionaries.prepare(build,audit,budget)
            aware,other=ranked_aware(training_lines(build),doc,freq,audit,budget)
            plan[fold]=(build,(freq,aware,doc))
            ledger[str(fold)]=dict(train=sorted(train),held=sorted(held),
                                  train_slots=len(build),fit_dictionary=info,aware=other)
            checkpoint(dict(stage="FITTING_DICTIONARY_CHECKED",view=view,fold=fold,
                            replaced=other["replaced_frequency"]))
        views[view]=dict(slots=len(rows),max_width=cap,source_lines=len(entries[view]),
                         fits=ledger,spelling={},masks={},word_ledger={},mask_ledger={})
        plans[view]=(plan,groups)
    if all(f["aware"]["passes"] for v in views.values() for f in v["fits"].values()):
        for vi,view in enumerate(VIEWS):
            plan,groups=plans[view]
            card=views[view]
            fits={}
            geoms={}
            for fold,(build,parts) in plan.items():
                fits[fold]=fitted_laws(build,parts,card["max_width"],audit,budget)
                card["fits"][str(fold)]["model"]=fits[fold][-1]
                geoms[fold]=tuple(boundaries.indices(p,audit) for p in parts)
                checkpoint(dict(stage="FIT_COMPLETE",view=view,fold=fold))
            words=category.score_rows(records[view],fits,budget)
            lines={g:measure_masks(r,geoms[folds[g]],audit,budget) for g,r in sorted(groups.items())}
            assert len(words)==len(lines)==len(groups)
            assert sum(len(r["lines"]) for r in lines.values())==card["source_lines"]
            if not owned:
                assert card["source_lines"]==(682,1575)[vi]
            card["word_ledger"]=words
            card["mask_ledger"]=lines
            card["spelling"]={p:assess(words,p,2139000+1000*vi+100*i,audit) for i,p in enumerate(PANELS)}
            card["masks"]={p:assess_masks(lines,p,2139500+1000*vi+100*i,audit)
                           for i,p in enumerate(MASK_PANELS)}
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    dictionaries.qualify()
    boundaries.qualify()
    doc=("a","b","c","cd","d")
    freq=("a","ab","b","c","d")
    lines=[("ab","c")]*5+[("cd","b")]*3+[("a","b")]*10
    p=crossing_counts(lines,(2,),False,lambda:None)
    assert p==crossing_counts(lines,(2,),True,lambda:None)
    assert p[0][2]["ab"]==5 and p[1][2]["ab"]==10 and not p[1][2]["cd"]
    for audit in (False,True):
        w,m=ranked_aware(lines,doc,freq,audit,lambda:None)
        assert w==doc and m["replaced_frequency"]==m["chosen_zero_crossings"]==1
    cases=(
        (True,"POSITIVE",True,"POSITIVE","EQUIVALENT","BOUNDARY_LABELS_SUPPORT_JOINT_ADEQUACY"),
        (True,"POSITIVE",True,"POSITIVE","NEGATIVE","BOUNDARY_GAIN_SPELLING_TRADEOFF"),
        (True,"POSITIVE",True,"POSITIVE","OPEN","BOUNDARY_GAIN_SPELLING_OPEN"),
        (True,"POSITIVE",False,"POSITIVE","EQUIVALENT","PARTIAL_BOUNDARY_IMPROVEMENT"),
        (True,"OPEN",False,"POSITIVE","OPEN","OPEN_OR_MIXED"),
        (False,"OPEN",False,"OPEN","OPEN","UNASSESSABLE_DICTIONARY_IDENTITY"),
    )
    for ready,gain,exact,cal,doc,answer in cases:
        word=dict(tests=dict(AWARE_OVER_DOC=dict(status=doc),AWARE_OVER_CAL_CLOCK=dict(status=cal)))
        mask=dict(support=dict(passes=True),test=dict(status=gain),counts=dict(aware_violations=int(not exact)),
                  aware_pruning=dict(passes=True))
        card=dict(fits={"0":dict(aware=dict(passes=ready))},spelling=dict(full=word,novel=word),masks=dict(FULL=mask))
        assert verdict({v:card for v in VIEWS})==answer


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
        assert len(encode(result)) < 12 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned_records():
    literals=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in grouped.owned_records():
        text=list(row["tokens"])
        units=list(row["units"])
        spans=list(row["spans"])
        line_number=int(row["locus_id"].rsplit(".",1)[1])
        if len(text)>=6 and line_number%2==0:
            for i,word in ((1,"abababab"),(2,"qada"),(3,"body")):
                text[i]=word
                if word=="abababab":
                    atoms=tuple((j,j+2,"Z7") for j in range(0,len(word),2))
                else:
                    atoms=tuple((j,j+1,literals[c]) for j,c in enumerate(word))
                units[i]=[u for _,_,u in atoms]
                spans[i]=[dict(start=a,end=b,code=u,rule_line=1) for a,b,u in atoms]
        yield row|dict(tokens=text,units=units,spans=spans),split,folds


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
        assert len(result["views"])==2
        for view in result["views"].values():
            assert view["spelling"] and all(p["support"]["passes"] for p in view["spelling"].values())
            assert view["masks"]["FULL"]["support"]["passes"]
            assert all(f["aware"]["passes"] for f in view["fits"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["all fitting window partitions and exact inside-to-crossing ranking",
                     "complete shortest cover and full spelling, joint verdict controls",
                     "two full invented routes under every required primary support"]))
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
