"""TRAIN page-vocabulary state comparison with shared learned word information."""
from collections import Counter
from math import fsum, log
from random import Random

import numpy as np

from src.statistics import page_vocabulary_profiles as profiles
from src.statistics.factored_word_rows import FactoredPrior, FactoredWordRows, compile_stock
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.two_scale_reuse import fit_weights
from tools import E2211 as base
from tools import page_bag_accounting as bag

VIEWS = ("ZL_EVA","IT_EVA")
MODELS = ("BASE","WORD_RESET","RECORD","PAGE")
GEN_MODELS = ("WORD_RESET","RECORD","PAGE")
OLD_GEN = ("BASE","HURDLE_FRESH","HURDLE_SUBSTITUTION_IDENTITY")
ALL_GEN = OLD_GEN+GEN_MODELS
CONTRASTS = (("PAGE_RECORD",3,2),("PAGE_WORD",3,1),("RECORD_WORD",2,1),
             ("PAGE_BASE",3,0),("RECORD_BASE",2,0),("WORD_BASE",1,0))


def projected(archive, models, split, folds, audit, owned, budget):
    assert archive["source_role"] == "DERIVED_E2230_TRAIN_PAGE_INVENTORY"
    assert archive["protected_access"] is False and archive["raw_frames_preserved"] is True
    assert archive["original_MS_first_words_omitted"] is True
    assert archive["new_fit_parameters"] == archive["new_generations"] == 0
    assert archive["original_generator_or_parent_verdicts_regraded"] is False
    assert models["prior_changes"] == models["stock_changes"] == models["vocabulary_offset_changes"] == 0
    original = models["original_models"]
    assert original["role"] == "FROZEN_TRAIN_MODEL_DEFINITION"
    assert original["protected_data_in_model_definitions"] is False
    alphabet = tuple(original["alphabet"])
    assert alphabet == base.ALPHABET
    if not owned:
        assert original["original_native_block_sha256"] == "213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2"
    frames,fits = {},{}
    for vi,view in enumerate(VIEWS):
        records = archive["views"][view]["frames"]
        assert len(records) == (682,1575)[vi]
        assert sum(len(x["text"].split(" ")) for x in records) == (5000,12676)[vi]
        assert len({x["group"] for x in records}) == ((45 if owned else 43),45)[vi]
        assert len({x["locus"] for x in records}) == len(records)
        assert records == sorted(records,key=lambda x:(x["page"],x["start"],x["locus"]))
        for row in records:
            assert split[row["group"]]["split"] == "train"
            assert row["page"] in split[row["group"]]["pages"] and row["fold"] == folds[row["group"]]
            words,indices = row["text"].split(" "),row["source_word_indices"]
            assert words and all(word and set(word) <= set(alphabet[:-1]) for word in words)
            assert len(words) == len(indices) and indices == sorted(set(indices)) and min(indices) >= 1
        frames[view],fits[view] = records,{}
        for fold in range(5):
            old = original["views"][view][str(fold)]
            fitting = [row for row in records if row["fold"] not in (fold,(fold+1)%5)]
            index = profiles.ProfileIndex(fitting)
            assert index.stock == frozenset(old["stock"])
            assert base.digest(sorted(index.stock)) == old["original_stock_sha256"]
            texts = [row["text"]+" " for row in fitting]
            assert base.digest(texts) == old["original_model_input_sha256"]
            assert sorted({row["group"] for row in fitting}) == sorted(old["train_groups"])
            assert sorted({row["group"] for row in records if row["fold"] == (fold+1)%5}) == sorted(old["reserve_groups"])
            assert sorted({row["group"] for row in records if row["fold"] == fold}) == sorted(old["held_train_groups"])
            prior = FactoredPrior(texts,alphabet,audit)
            assert np.max(abs(prior.p-np.array(old["prior"]))) < 1e-12
            prior.p.flags.writeable = False
            fits[view][fold] = dict(prior=prior,index=index,stock=index.stock,
                compiled=compile_stock(index.stock,alphabet),vocabulary_offset=old["vocabulary_offset"],
                fold=fold,original=old)
            budget()
    return frames,fits


def reserve_fit(records, fit, audit=False, budget=lambda:None):
    totals = Counter()
    for row in records:
        totals[row["group"]] += len(row["text"].split(" "))
    cases,vectors,identities = [],[],[]
    index,offset = fit["index"],fit["vocabulary_offset"]
    page = None
    for row in records:
        if row["page"] != page:
            rows = CounterWordRows(fit["prior"]) if audit else FactoredWordRows(fit["prior"])
            page = row["page"]
        rows.reset_context()
        for position,word in enumerate(row["text"].split(" ")):
            fresh = FactoredVocabularyKernel(rows,fit["compiled"],len(word),audit)
            if word in index.stock:
                _,normalizer = fresh.adjusted(offset)
                class_log = fresh.log_known-normalizer
                base_log = fresh.log_probability(word,index.stock,offset)
                empirical = fsum(float(p)*float(e) for p,e in zip(index.prior,index.empirical(word,audit),strict=True))
                assert empirical > 0
                vectors.append(np.array([base_log,-np.inf,class_log+log(empirical)]))
                cases.append(dict(weight=1000/totals[row["group"]]))
                identities.append([row["locus"],position])
            rows.observe_word(word)
        budget()
    fitted = fit_weights(cases,vectors,"WORD")
    support = dict(words=sum(totals.values()),known_words=len(cases),groups=len(totals))
    support["passes"] = support["words"] >= 200 and support["known_words"] >= 100 and support["groups"] >= 6
    return dict(fitted,alpha=fitted["weights"][2],support=support,
                equal_group_allword_denominators=dict(totals),records_sha256=base.digest(records),
                known_identity_sha256=base.digest(identities),
                known_cases_only_exact_constant_unfamiliar_terms_omitted=True)


def forecast(records, fit, alpha, audit=False, budget=lambda:None):
    result = []
    index = fit["index"]
    page = None
    for row in records:
        if row["page"] != page:
            rows = CounterWordRows(fit["prior"]) if audit else FactoredWordRows(fit["prior"])
            filters = [profiles.ProfileFilter(index,alpha,mode,audit) for mode in GEN_MODELS]
            page = row["page"]
        rows.reset_context()
        for filter in filters:
            filter.begin_record()
        for position,word in enumerate(row["text"].split(" ")):
            fresh = FactoredVocabularyKernel(rows,fit["compiled"],len(word),audit)
            baseline = fresh.log_probability(word,index.stock,fit["vocabulary_offset"])
            scores = [baseline]+[filter.log_probability(fresh,word,fit["vocabulary_offset"]) for filter in filters]
            unknown = word not in index.stock
            if unknown:
                assert all(value == baseline for value in scores)
            result.append(dict(locus=row["locus"],position=position,unknown=unknown,
                               scores=[float(value/log(2)) for value in scores]))
            rows.observe_word(word)
        budget()
    return result


def draw(records, fit, alpha, mode, seed, audit=False, budget=lambda:None):
    rng,page = Random(seed),None
    texts = []
    diagnostics = dict(empirical_channel=0,missing_width_backoff=0,base_attempts=0,positive_complement=0)
    for row in records:
        if row["page"] != page:
            rows = CounterWordRows(fit["prior"]) if audit else FactoredWordRows(fit["prior"])
            filter = profiles.ProfileFilter(fit["index"],alpha,mode,audit)
            page = row["page"]
        rows.reset_context()
        filter.begin_record()
        words = []
        for width in map(len,row["text"].split(" ")):
            fresh = FactoredVocabularyKernel(rows,fit["compiled"],width,audit)
            sample = filter.draw(fresh,fit["vocabulary_offset"],rng)
            word = sample["word"]
            words.append(word)
            rows.observe_word(word)
            for key in diagnostics:
                diagnostics[key] += sample[key]
        texts.append(" ".join(words))
        budget()
    return dict(texts=texts,diagnostics=diagnostics)


def score_panels(words):
    result = {name:dict(n=0,sums=[0.]*len(MODELS)) for name in ("FULL","UNFAMILIAR","FAMILIAR")}
    for word in words:
        for panel in ("FULL","UNFAMILIAR" if word["unknown"] else "FAMILIAR"):
            result[panel]["n"] += 1
            result[panel]["sums"] = [a+b for a,b in zip(result[panel]["sums"],word["scores"],strict=True)]
    return result


def assess(book,vi,audit=False):
    support = dict(groups=len(book),records=sum(row["records"] for row in book.values()),
        within_pair_groups=sum(row["observed"][3] > 0 for row in book.values()),
        adjacent_pair_groups=sum(row["observed"][6] > 0 for row in book.values()))
    support["passes"] = support["records"] >= 200 and min(
        support["groups"],support["within_pair_groups"],support["adjacent_pair_groups"]) >= 20
    forecasts = {}
    for pi,panel in enumerate(("FULL","UNFAMILIAR","FAMILIAR")):
        cells = {g:row[panel] for g,row in book.items() if row[panel]["n"]}
        n = sum(x["n"] for x in cells.values())
        passes = n >= 150 and len(cells) >= 20
        tests = {}
        for ci,(name,plus,minus) in enumerate(CONTRASTS):
            values = {g:(row["sums"][plus]-row["sums"][minus])/row["n"] for g,row in cells.items()}
            tests[name] = (base.estimate(values,2232100+100000*vi+100*pi+ci,.02,audit)
                           if passes else dict(status="UNASSESSABLE"))
        forecasts[panel] = dict(n=n,groups=len(cells),passes=passes,tests=tests)
    observed = np.mean([base.rates(row["observed"]) for row in book.values()],axis=0)
    generation = {}
    for model in ALL_GEN:
        draws = np.array([np.mean([base.rates(row["generation"][model][i]["moments"])
                                  for row in book.values()],axis=0) for i in range(19)])
        tests = {}
        for i,(metric,margin) in enumerate(zip(base.METRICS,base.MARGINS,strict=True)):
            low,high,mean = float(draws[:,i].min()),float(draws[:,i].max()),float(draws[:,i].mean())
            tests[metric] = dict(actual=float(observed[i]),mean=mean,range=[low,high],margin=margin,
                supplied=i == 0,passes=bool(low <= observed[i] <= high and abs(mean-observed[i]) <= margin))
        generation[model] = dict(tests=tests,joint=all(tests[m]["passes"] for m in base.METRICS[1:]))
    return dict(support=support,forecasts=forecasts,generation=generation)


def verdict(views):
    panels = [views[v]["assessment"] for v in VIEWS]
    if not all(p["support"]["passes"] and all(p["forecasts"][x]["passes"]
               for x in ("FULL","UNFAMILIAR")) for p in panels):
        return "UNASSESSABLE_VOCABULARY_STATE"
    full = [p["forecasts"]["FULL"]["tests"] for p in panels]
    page_wins = all(t["PAGE_RECORD"]["status"] == t["PAGE_WORD"]["status"] == t["PAGE_BASE"]["status"] == "POSITIVE" for t in full)
    record_wins = all(t["PAGE_RECORD"]["status"] == "NEGATIVE" and
                      t["RECORD_WORD"]["status"] == t["RECORD_BASE"]["status"] == "POSITIVE" for t in full)
    if page_wins or record_wins:
        winner = "PAGE" if page_wins else "RECORD"
        joint = all(p["generation"][winner]["joint"] for p in panels)
        return winner+("_PREDICTIVE_AND_CONDITIONAL_JOINT" if joint else "_PREDICTIVE_ONLY")
    if all(t["PAGE_RECORD"]["status"] == "EQUIVALENT" for t in full):
        return "PERSISTENCE_WITHIN_PRACTICAL_BAND"
    return "OPEN_OR_MIXED_VOCABULARY_STATE"


def evaluate(archive,models,split,folds,audit,owned,budget,checkpoint,seal,save_generation):
    frames,fits = projected(archive,models,split,folds,audit,owned,budget)
    packet = dict(role="TRAIN_PAGE_VOCABULARY_EXPERTS",models={},new_scalar_rates=10,
                  original_models=models["original_models"],all_reserve_fits_before_query=True,
                  frame_digests={v:base.digest(r) for v,r in frames.items()})
    for view in VIEWS:
        packet["models"][view] = {}
        for fold,fit in fits[view].items():
            reserve = [r for r in frames[view] if r["fold"] == (fold+1)%5]
            fitted = reserve_fit(reserve,fit,audit,budget)
            packet["models"][view][str(fold)] = dict(fit=fitted,index=fit["index"].export())
            fit["alpha"] = fitted["alpha"]
            checkpoint(dict(stage="RESERVE_FIT_COMPLETE",view=view,fold=fold,support=fitted["support"]))
    if not all(x["fit"]["support"]["passes"] for v in packet["models"].values() for x in v.values()):
        seal(packet)
        return dict(outcome="UNASSESSABLE_RESERVE_VOCABULARY_STATE",models=packet,views={})
    seal(packet)
    views = {}
    for vi,view in enumerate(VIEWS):
        book = {}
        source = archive["views"][view]
        for gi,group in enumerate(sorted(source["book"])):
            records = [r for r in frames[view] if r["group"] == group]
            fold = records[0]["fold"]
            assert all(r["fold"] == fold for r in records)
            fit = fits[view][fold]
            words = forecast(records,fit,fit["alpha"],audit,budget)
            observed = base.moments(records,[r["text"] for r in records],fit["stock"],audit)
            actual_bag = bag.measure(records,[r["text"] for r in records],audit,budget)
            old_actual = source["book"][group]["actual"]
            assert actual_bag == old_actual
            strings,generation,bags = {},{},{}
            for mi,model in enumerate(ALL_GEN):
                strings[model],generation[model],bags[model] = [],[],[]
                for draw_index in range(19):
                    if model in OLD_GEN:
                        texts = source["generation_texts"][group][model][draw_index]
                        diagnostics = {}
                    else:
                        seed = 2232000+100000*vi+10000*fold+100*gi+1000000*mi+draw_index
                        sample = draw(records,fit,fit["alpha"],model,seed,audit,budget)
                        texts,diagnostics = sample["texts"],sample["diagnostics"]
                    moments = base.moments(records,texts,fit["stock"],audit)
                    assert [moments[i] for i in (0,1,3,6)] == [observed[i] for i in (0,1,3,6)]
                    counted = bag.measure(records,texts,audit,budget)
                    if model in OLD_GEN:
                        assert counted == source["book"][group]["generation"][model][draw_index]
                    bags[model].append(counted)
                    strings[model].append(texts)
                    generation[model].append(dict(moments=moments,sha256=base.digest(texts),diagnostics=diagnostics))
                    checkpoint(dict(stage="COHORT_COMPLETE",view=view,group=group,model=model,draw=draw_index))
            sidecar = save_generation(view,group,strings)
            book[group] = dict(fold=fold,records=len(records),words=words,observed=observed,
                generation=generation,generation_sha256=base.digest(strings),generation_sidecar=sidecar,
                bag_actual=actual_bag,bag_components={model:bag.components(actual_bag,bags[model]) for model in ALL_GEN},
                **score_panels(words))
            checkpoint(dict(stage="GROUP_COMPLETE",view=view,group=group))
        views[view] = dict(frames=frames[view],book=book,assessment=assess(book,vi,audit))
        budget()
    return dict(outcome=verdict(views),views=views,source_role="DERIVED_TRAIN_VOCABULARY_STATE_COMPARISON",
        protected_access=False,raw_frames_preserved=True,original_MS_first_words_omitted=True,
        supplied_record_layout_wordwidths_and_page_identity=True,target_page_inventory_supplied=False,
        target_hand_section_or_Currier_labels_supplied=False,new_scalar_rates=10,
        empirical_expert_capacity_supplied=True,original_base_priors_stocks_and_offsets_changed=False,
        unfamiliar_word_probability_exactly_BASE_on_observed_history=True,
        original_model_verdicts_regraded=False,pristine_confirmation=False)
