"""Rebuild new-output expert counts, dense forecasts, fits and exact cohort accounting."""
from collections import Counter, defaultdict
from math import comb, exp, fsum, log
from pathlib import Path
from types import SimpleNamespace
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2232 as run
from tools.E2231_verify import reference_measure
from tools.E2230_verify import indexed_counts
from tools.reused_recall_calibration import CounterForwardRows
from src.statistics import vocabulary_tilt as dense
from src.statistics.two_scale_reuse import fit_weights

study = run.study


def check_index(records, old):
    page_counts = defaultdict(Counter)
    page_group = {}
    for row in records:
        page_counts[row["page"]].update(row["text"].split(" "))
        page_group[row["page"]] = row["group"]
    pages = sorted(page_counts)
    group_pages = Counter(page_group.values())
    prior = [1/(len(group_pages)*group_pages[page_group[p]]) for p in pages]
    counts = sum(page_counts.values(),Counter())
    expected = dict(pages=pages,counts={p:dict(page_counts[p]) for p in pages},
        groups=page_group,prior=prior,global_counts=dict(counts),
        positive_count_cells=sum(len(c) for c in page_counts.values()),experts=len(pages),
        physical_groups=len(group_pages),missing_width_backoff="FITTING_GLOBAL_SAME_WIDTH")
    assert expected == old
    return expected


def empirical(index,word):
    width = len(word)
    global_counts = index["global_counts"]
    global_total = sum(n for w,n in global_counts.items() if len(w) == width)
    values = []
    for page in index["pages"]:
        counts = index["counts"][page]
        total = sum(n for w,n in counts.items() if len(w) == width)
        values.append(counts.get(word,0)/total if total else global_counts[word]/global_total)
    return np.array(values)


def dense_model(definition,alphabet):
    return SimpleNamespace(p=np.array(definition["prior"]),start=len(alphabet),
        alphabet=alphabet,index={c:i for i,c in enumerate(alphabet)})


def reserve(records,definition,index,alphabet,budget):
    prior = dense_model(definition,alphabet)
    stock = frozenset(definition["stock"])
    compiled = dense.compile_stock(stock,alphabet)
    totals = Counter()
    for row in records:
        totals[row["group"]] += len(row["text"].split(" "))
    cases,vectors,identities = [],[],[]
    page = None
    for row in records:
        if page != row["page"]:
            rows,page = CounterForwardRows(prior),row["page"]
        rows.reset_context()
        for position,word in enumerate(row["text"].split(" ")):
            fresh = dense.WordKernel(rows,compiled,len(word),True)
            if word in stock:
                _,normalizer = fresh.adjusted(definition["vocabulary_offset"])
                empirical_mass = fsum(float(p)*float(e) for p,e in zip(index["prior"],empirical(index,word),strict=True))
                vectors.append(np.array([fresh.log_probability(word,stock,definition["vocabulary_offset"]),
                    -np.inf,fresh.log_known-normalizer+log(empirical_mass)]))
                cases.append(dict(weight=1000/totals[row["group"]]))
                identities.append([row["locus"],position])
            rows.observe_word(word)
        budget()
    fit = fit_weights(cases,vectors,"WORD")
    support = dict(words=sum(totals.values()),known_words=len(cases),groups=len(totals))
    support["passes"] = support["words"] >= 200 and support["known_words"] >= 100 and support["groups"] >= 6
    return dict(fit,alpha=fit["weights"][2],support=support,
        equal_group_allword_denominators=dict(totals),records_sha256=study.base.digest(records),
        known_identity_sha256=study.base.digest(identities),
        known_cases_only_exact_constant_unfamiliar_terms_omitted=True)


def prefix_forecasts(records,definition,index,alpha,alphabet,budget):
    prior = dense_model(definition,alphabet)
    stock = frozenset(definition["stock"])
    compiled = dense.compile_stock(stock,alphabet)
    logprior = np.log(index["prior"])
    page = None
    result = []
    for row in records:
        if page != row["page"]:
            rows,page = CounterForwardRows(prior),row["page"]
            accumulators = [np.zeros(len(logprior)) for _ in study.GEN_MODELS]
        rows.reset_context()
        accumulators[1] = np.zeros(len(logprior))
        for position,word in enumerate(row["text"].split(" ")):
            accumulators[0] = np.zeros(len(logprior))
            fresh = dense.WordKernel(rows,compiled,len(word),True)
            base = fresh.log_probability(word,stock,definition["vocabulary_offset"])
            scores = [base]
            unknown = word not in stock
            if unknown:
                scores += [base]*3
            else:
                _,normalizer = fresh.adjusted(definition["vocabulary_offset"])
                class_log = fresh.log_known-normalizer
                values = empirical(index,word)
                emissions = []
                for value in values:
                    terms = [log(1-alpha)+base-class_log]
                    if value:
                        terms.append(log(alpha)+log(value))
                    emissions.append(dense.log_sum(terms))
                emissions = np.array(emissions)
                for accumulator in accumulators:
                    before = dense.log_sum(logprior+accumulator)
                    accumulator += emissions
                    after = dense.log_sum(logprior+accumulator)
                    scores.append(class_log+after-before)
            result.append(dict(locus=row["locus"],position=position,unknown=unknown,
                scores=[float(x/log(2)) for x in scores]))
            rows.observe_word(word)
        budget()
    return result


def recount(records,texts,stock):
    indexed = indexed_counts(texts,stock)
    exact,adjacent,adjacent_exact = 0,0,0
    previous = None
    for row,text in zip(records,texts,strict=True):
        words = text.split(" ")
        counts = Counter(words)
        exact += sum(comb(n,2) for n in counts.values())
        if previous is not None and previous[0] == row["page"]:
            adjacent += len(previous[1])*len(words)
            left = Counter(previous[1])
            adjacent_exact += sum(n*counts.get(w,0) for w,n in left.items())
        previous = row["page"],words
    return [indexed["records"],indexed["words"],indexed["unfamiliar"],indexed["all_pairs"],
            exact,indexed["near_pairs"],adjacent,adjacent_exact]


def verify(directory):
    started,peak = time.monotonic(),0
    def budget():
        nonlocal peak
        peak = max(peak,run.files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < run.HARD_SECONDS
    p,a = run.load(directory+"/producer_complete.json"),run.load(directory+"/auditor_complete.json")
    assert p["status"] == "COMPLETE" and a["status"] == "AUDIT_PASS"
    assert p["freeze_commit"] == a["freeze_commit"]
    for receipt in (p,a):
        assert all(run.files.digest(ROOT/path) == sha for path,sha in receipt["outputs"].items())
    path = directory+"/producer.json.gz"
    data = run.read_archive(path,p["outputs"][path],run.MAIN_BYTES)
    path = directory+"/producer_models.json.gz"
    packet = run.read_archive(path,p["outputs"][path],run.TABLE_BYTES)
    if not data["views"]:
        assert data["outcome"] == "UNASSESSABLE_RESERVE_VOCABULARY_STATE"
        result = dict(status="PASS",unassessable=True,original_source_file_admissions=0)
        run.write(directory+"/independent_verification.json",result)
        return result
    alphabet = tuple(packet["original_models"]["alphabet"])
    maximum,cohorts,targets,records_count,fits_count = [0.,""],0,0,0,0
    for vi,view in enumerate(study.VIEWS):
        source = data["views"][view]
        frames = source["frames"]
        assert study.base.digest(frames) == packet["frame_digests"][view]
        for fold in range(5):
            definition = packet["original_models"]["views"][view][str(fold)]
            training = [r for r in frames if r["fold"] not in (fold,(fold+1)%5)]
            saved = packet["models"][view][str(fold)]
            index = check_index(training,saved["index"])
            assert set(index["global_counts"]) == set(definition["stock"])
            assert study.base.digest(sorted(index["global_counts"])) == definition["original_stock_sha256"]
            texts = [r["text"]+" " for r in training]
            assert study.base.digest(texts) == definition["original_model_input_sha256"]
            prior = study.FactoredPrior(texts,alphabet,True)
            assert np.max(abs(prior.p-np.array(definition["prior"]))) < 1e-12
            reserved = [r for r in frames if r["fold"] == (fold+1)%5]
            proof = reserve(reserved,definition,index,alphabet,budget)
            maximum = run.compare(proof,saved["fit"],"reserve/"+view+"/"+str(fold),maximum)
            fits_count += 1
        rebuilt = {}
        for group,saved in source["book"].items():
            rows = [r for r in frames if r["group"] == group]
            fold = str(saved["fold"])
            model = packet["models"][view][fold]
            definition = packet["original_models"]["views"][view][fold]
            scored = prefix_forecasts(rows,definition,model["index"],model["fit"]["alpha"],alphabet,budget)
            maximum = run.compare(scored,saved["words"],"forecast/"+view+"/"+group,maximum)
            stock = frozenset(definition["stock"])
            actual_texts = [r["text"] for r in rows]
            observed = recount(rows,actual_texts,stock)
            assert observed == saved["observed"]
            actual_bag = reference_measure(rows,actual_texts)
            assert actual_bag == saved["bag_actual"]
            sidecar = directory+"/generation/producer/"+view+"/"+group+".json.gz"
            strings = run.read_archive(sidecar,p["outputs"][sidecar],run.GENERATION_BYTES)
            assert study.base.digest(strings) == saved["generation_sha256"]
            for name in study.ALL_GEN:
                counted = []
                assert len(strings[name]) == 19
                for i,texts in enumerate(strings[name]):
                    assert study.base.digest(texts) == saved["generation"][name][i]["sha256"]
                    assert len(texts) == len(rows)
                    assert all([len(w) for w in text.split(" ")] == [len(w) for w in r["text"].split(" ")]
                               for r,text in zip(rows,texts,strict=True))
                    assert recount(rows,texts,stock) == saved["generation"][name][i]["moments"]
                    counted.append(reference_measure(rows,texts))
                    cohorts += 1
                    budget()
                proof = study.bag.components(actual_bag,counted)
                maximum = run.compare(proof,saved["bag_components"][name],"bag/"+view+"/"+group+"/"+name,maximum)
            panels = study.score_panels(scored)
            for name,value in panels.items():
                maximum = run.compare(value,saved[name],"panels/"+name,maximum)
            rebuilt[group] = dict(saved,words=scored,observed=observed,**panels)
            targets += len(scored)
            records_count += len(rows)
            budget()
        maximum = run.compare(study.assess(rebuilt,vi,True),source["assessment"],"assessment/"+view,maximum)
    assert study.verdict(data["views"]) == data["outcome"]
    result = dict(status="PASS",seconds=time.monotonic()-started,peak_working_set_bytes=peak,
        maximum_delta=maximum,fit_count=fits_count,targets=targets,records=records_count,cohorts=cohorts,
        original_source_file_admissions=0,
        forecast_method="DENSE_WORD_LAWS_AND_DIRECT_EXPERT_PREFIX_PRODUCTS",
        count_methods="DELETION_BUCKETS_AND_WEIGHTED_TYPE_PAGE_GRAPHS",
        established_fit_and_inference_and_exact_component_helpers_reused=True)
    run.write(directory+"/independent_verification.json",result)
    return result


if __name__ == "__main__":
    print(json.dumps(verify(sys.argv[1])))
