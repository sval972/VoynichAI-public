"""Rebuild exact page expectations by weighted word-type graphs on new output."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2231 as run
from tools import page_bag_accounting as study
from tools.pair_class_accounting import pair_counts


def reference_measure(records,texts):
    raw = pair_counts(texts,set())
    pools = defaultdict(lambda:defaultdict(Counter))
    slots,maximum = defaultdict(Counter),defaultdict(Counter)
    for row,text in zip(records,texts,strict=True):
        words = text.split(" ")
        assert [len(w) for w in words] == [len(w) for w in row["text"].split(" ")]
        counts = Counter(map(len,words))
        for word in words:
            pools[row["page"]][len(word)][word] += 1
        for width,n in counts.items():
            slots[row["page"]][width] += comb(n,2)
            maximum[row["page"]][width] = max(maximum[row["page"]][width],n)
    pages,total = {},Fraction(0)
    for page,bins in sorted(pools.items()):
        widths,expected = {},Fraction(0)
        for width,counts in sorted(bins.items()):
            words = sorted(counts)
            n = sum(counts.values())
            pairs = comb(n,2)
            near = sum(counts[a]*counts[b] for i,a in enumerate(words) for b in words[:i]
                       if sum(x != y for x,y in zip(a,b,strict=True)) == 1)
            positions = slots[page][width]
            value = Fraction(positions*near,pairs) if pairs else Fraction(0)
            expected += value
            widths[str(width)] = dict(words=n,inventory_pairs=pairs,inventory_near=near,
                record_slot_pairs=positions,expectation=str(value),
                cross_record_words=n > maximum[page][width],
                nontrivial=bool(positions and n > maximum[page][width] and 0 < near < pairs))
        pages[page] = dict(widths=widths,expectation=str(expected))
        total += expected
    return dict(records=raw["records"],words=raw["words"],pairs=raw["all_pairs"],near=raw["near_pairs"],
                expected=str(total),pages=pages,
                nontrivial_page_width_cells=sum(v["nontrivial"] for page in pages.values() for v in page["widths"].values()))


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
    path = directory+"/producer_projection.json.gz"
    projection = run.read_archive(path,p["outputs"][path],run.MAIN_BYTES)
    maximum,cohorts,records,words,pages = [0.,""],0,0,0,0
    for vi,view in enumerate(study.VIEWS):
        source = data["views"][view]
        frames = source["frames"]
        assert sha256(run.files.encode(frames)).hexdigest() == projection["frame_digests"][view]
        rebuilt = {}
        for group,saved in source["book"].items():
            rows = [row for row in frames if row["group"] == group]
            actual = reference_measure(rows,[row["text"] for row in rows])
            assert actual == saved["actual"]
            old = source["original_validation"][group]
            run.study.check(actual,old["old_observed"])
            strings = source["generation_texts"][group]
            assert sha256(run.files.encode(strings)).hexdigest() == old["generation_sha256"]
            generation = {}
            for model in study.MODELS:
                generation[model] = []
                for draw,texts in enumerate(strings[model]):
                    counted = reference_measure(rows,texts)
                    assert counted == saved["generation"][model][draw]
                    assert sha256(run.files.encode(texts)).hexdigest() == old["generation_hashes"][model][draw]
                    run.study.check(counted,old["old_generation"][model][draw])
                    generation[model].append(counted)
                    cohorts += 1
                    pages += len(counted["pages"])
                exact = study.components(actual,generation[model])["exact"]
                assert Fraction(exact["inventory"])+Fraction(exact["association"]) == Fraction(exact["gap"])
            rebuilt[group] = dict(saved,actual=actual,generation=generation)
            records += actual["records"]
            words += actual["words"]
            budget()
        for model in study.MODELS:
            proof = study.infer(rebuilt,model,2231100+100000*vi,True)
            maximum = run.compare(proof,source["assessment"][model],"new_output/"+view+"/"+model,maximum)
            budget()
    assert study.verdict(data["views"]) == data["outcome"]
    proof = dict(status="PASS",seconds=time.monotonic()-started,peak_working_set_bytes=peak,
                 maximum_delta=maximum,records=records,words=words,cohorts=cohorts,
                 generated_page_entries=pages,original_source_file_admissions=0,
                 expectation_method="WEIGHTED_TYPE_GRAPH_WITH_EXACT_RATIONAL_ACCOUNTING",
                 qualified_linear_group_inference_reused=True)
    run.write(directory+"/independent_verification.json",proof)
    return proof


if __name__ == "__main__":
    print(json.dumps(verify(sys.argv[1])))
