"""Rebuild new-output pairs by deletion buckets and point bounds at precision50."""
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2230 as run
from tools import pair_class_accounting as study


def indexed_counts(texts, stock):
    cells = {}
    records = words = unfamiliar = all_pairs = 0
    for text in texts:
        tokens = text.split(" ")
        counts = Counter(tokens)
        width_counts, buckets = defaultdict(lambda:[0,0]), defaultdict(list)
        records += 1
        words += len(tokens)
        unfamiliar += sum(count for word,count in counts.items() if word not in stock)
        all_pairs += comb(len(tokens),2)
        for word,count in counts.items():
            unknown = int(word not in stock)
            width_counts[len(word)][unknown] += count
            for position in range(len(word)):
                buckets[len(word),position,word[:position],word[position+1:]].append((word,count,unknown))
        for width,(known,novel) in width_counts.items():
            for kind,n in enumerate((comb(known,2),known*novel,comb(novel,2))):
                if n:
                    cells.setdefault(study.cell_key(width,kind),[0,0])[0] += n
        for (width,position,prefix,suffix),members in buckets.items():
            for left,right in combinations(members,2):
                assert left[0] != right[0]
                key = study.cell_key(width,left[2]+right[2])
                cells[key][1] += left[1]*right[1]
    cells = dict(sorted(cells.items()))
    return dict(records=records,words=words,unfamiliar=unfamiliar,all_pairs=all_pairs,
                same_width_pairs=sum(row[0] for row in cells.values()),
                near_pairs=sum(row[1] for row in cells.values()),cells=cells)


def decimal_point(book, model):
    cells = sorted({key for row in book.values() for counts in [row["observed"]]+row["generation"][model]
                    for key in counts["cells"]})
    with localcontext() as ctx:
        ctx.prec = 50
        totals = {key:[Decimal(0) for _ in range(4)] for key in cells}
        divisor = Decimal(len(book))
        for row in book.values():
            denominator = Decimal(row["observed"]["all_pairs"])*divisor
            for key in cells:
                n,y = row["observed"]["cells"].get(key,[0,0])
                totals[key][0] += Decimal(n)/denominator
                totals[key][1] += Decimal(y)/denominator
                n = sum(c["cells"].get(key,[0,0])[0] for c in row["generation"][model])
                y = sum(c["cells"].get(key,[0,0])[1] for c in row["generation"][model])
                totals[key][2] += Decimal(n)/Decimal(19)/denominator
                totals[key][3] += Decimal(y)/Decimal(19)/denominator
        observed = sum((row[1] for row in totals.values()),Decimal(0))
        generated = sum((row[3] for row in totals.values()),Decimal(0))
        low,missing = Decimal(0),Decimal(0)
        for no,yo,ng,yg in totals.values():
            if ng:
                low += no*yg/ng
            else:
                missing += no
        high = low+missing
        return dict(observed=float(observed),generated=float(generated),raw_gap=float(observed-generated),
                    counterfactual=[float(low),float(high)],residual=[float(observed-high),float(observed-low)],
                    mixture=[float(low-generated),float(high-generated)],unidentified_mass=float(missing))


def verify(directory):
    started,peak = time.monotonic(),0
    def budget():
        nonlocal peak
        peak = max(peak,run.files.working_set())
        assert peak < 384*1024**2 and time.monotonic()-started < run.HARD_SECONDS
    p = run.load(directory+"/producer_complete.json")
    a = run.load(directory+"/auditor_complete.json")
    assert p["status"] == "COMPLETE" and a["status"] == "AUDIT_PASS"
    assert p["freeze_commit"] == a["freeze_commit"]
    for receipt in (p,a):
        assert all(run.files.digest(ROOT/path) == value for path,value in receipt["outputs"].items())
    path = directory+"/producer.json.gz"
    data = run.read_archive(path,p["outputs"][path],run.MAIN_BYTES)
    path = directory+"/producer_stocks.json.gz"
    packet = run.read_archive(path,p["outputs"][path],run.MAIN_BYTES)
    maximum,cohorts,records,targets = [0.,""],0,0,0
    for vi,view in enumerate(study.VIEWS):
        source = data["views"][view]
        frames = source["frames"]
        assert sha256(run.files.encode(frames)).hexdigest() == packet["frame_digests"][view]
        assert packet["definitions"][view] == source["stocks"]
        stocks = {}
        for fold in range(5):
            definition = source["stocks"][str(fold)]
            fitting = [row for row in frames if row["fold"] not in (fold,(fold+1)%5)]
            stock = frozenset(word for row in fitting for word in row["text"].split(" "))
            assert sorted(stock) == definition["stock"]
            assert sha256(run.files.encode(sorted(stock))).hexdigest() == definition["original_stock_sha256"]
            assert sha256(run.files.encode([row["text"]+" " for row in fitting])).hexdigest() == definition["original_model_input_sha256"]
            stocks[str(fold)] = stock
        rebuilt = {}
        for group,saved in source["book"].items():
            rows = [row for row in frames if row["group"] == group]
            assert all(row["fold"] == saved["fold"] for row in rows)
            stock = stocks[str(saved["fold"])]
            actual = [row["text"] for row in rows]
            observed = indexed_counts(actual,stock)
            assert observed == saved["observed"]
            original = source["original_validation"][group]
            run.study.check_counts(observed,original["observed"])
            generated = source["generation_texts"][group]
            assert sha256(run.files.encode(generated)).hexdigest() == original["generation_sha256"]
            generation = {}
            for model in study.MODELS:
                assert len(generated[model]) == 19
                generation[model] = []
                for draw,texts in enumerate(generated[model]):
                    assert [[len(w) for w in text.split(" ")] for text in texts] == [
                        [len(w) for w in text.split(" ")] for text in actual]
                    counted = indexed_counts(texts,stock)
                    assert counted == saved["generation"][model][draw]
                    old = original["generation"][model][draw]
                    assert sha256(run.files.encode(texts)).hexdigest() == old["sha256"]
                    run.study.check_counts(counted,old["moments"])
                    generation[model].append(counted)
                    cohorts += 1
            rebuilt[group] = dict(saved,observed=observed,generation=generation)
            records += observed["records"]
            targets += observed["words"]
            budget()
        indices = study.draw_indices(len(rebuilt),2230100+100000*vi)
        assert indices == source["resample_indices"]
        for model in study.MODELS:
            assessment = study.infer(rebuilt,model,indices,True,budget)
            maximum = run.compare(assessment,source["assessment"][model],"reconstruction/"+view+"/"+model,maximum)
            if assessment["status"] != "UNASSESSABLE":
                point = decimal_point(rebuilt,model)
                observed = {key:assessment["point"][key] for key in point}
                maximum = run.compare(point,observed,"precision50_point/"+view+"/"+model,maximum)
    assert study.verdict(data["views"]) == data["outcome"]
    proof = dict(status="PASS",seconds=time.monotonic()-started,peak_working_set_bytes=peak,
                 maximum_delta=maximum,record_count=records,actual_word_count=targets,
                 cohort_count=cohorts,original_source_file_admissions=0,
                 counting_path="DELETION_PATTERN_BUCKETS",point_arithmetic_precision=50,
                 qualified_bootstrap_and_decision_primitives_reused=True)
    run.write(directory+"/independent_verification.json",proof)
    return proof


if __name__ == "__main__":
    print(json.dumps(verify(sys.argv[1])))
