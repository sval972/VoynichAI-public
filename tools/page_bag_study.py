"""Apply exact retained-page inventory accounting to the unchanged E2230 corpus."""
from fractions import Fraction
from hashlib import sha256

from tools import page_bag_accounting as accounting

MODELS,VIEWS = accounting.MODELS,accounting.VIEWS


def digest(value, encode):
    return sha256(encode(value)).hexdigest()


def check(counts, original):
    assert [counts[k] for k in ("records","words","pairs","near")] == [
        original[k] for k in ("records","words","all_pairs","near_pairs")]


def evaluate(sources, split, folds, audit, owned, read, encode, checkpoint, seal, budget):
    assert len(sources) == 1
    archive = read(next(iter(sources)))
    assert archive["source_role"] == "DERIVED_E2228_TRAIN_PAIR_COMPOSITION"
    assert archive["protected_access"] is False and archive["raw_frames_preserved"] is True
    assert archive["original_MS_first_words_omitted"] is True
    assert archive["original_groups_widths_cohorts_and_definitions_preserved"] is True
    assert archive["new_fit_parameters"] == archive["fitting_stock_changes"] == archive["new_generations"] == 0
    assert archive["original_study_verdicts_regraded"] is False
    frames_by_view = {}
    for vi,view in enumerate(VIEWS):
        frames = archive["views"][view]["frames"]
        assert len(frames) == (682,1575)[vi]
        assert sum(len(row["text"].split(" ")) for row in frames) == (5000,12676)[vi]
        groups = {row["group"] for row in frames}
        assert len(groups) == ((45 if owned else 43),45)[vi]
        assert groups == set(archive["views"][view]["book"])
        assert len({row["locus"] for row in frames}) == len(frames)
        for row in frames:
            assert split[row["group"]]["split"] == "train"
            assert row["page"] in split[row["group"]]["pages"] and row["fold"] == folds[row["group"]]
            tokens,indices = row["text"].split(" "),row["source_word_indices"]
            assert all(tokens) and len(tokens) == len(indices) and indices == sorted(set(indices)) and min(indices) >= 1
        frames_by_view[view] = frames
    projection = dict(role="E2230_FIXED_CORPUS_PROJECTION",original_source_role=archive["source_role"],
                      frame_digests={view:digest(frames,encode) for view,frames in frames_by_view.items()},
                      new_fits=0,new_generations=0)
    seal(projection)
    fingerprint = digest(projection,encode)
    views = {}
    for vi,view in enumerate(VIEWS):
        source = archive["views"][view]
        frames = frames_by_view[view]
        book,texts_by_group,validation = {},{},{}
        for group in sorted(source["book"]):
            rows = [row for row in frames if row["group"] == group]
            actual_texts = [row["text"] for row in rows]
            actual = accounting.measure(rows,actual_texts,audit,budget)
            old = source["book"][group]
            assert all(row["fold"] == old["fold"] for row in rows)
            check(actual,old["observed"])
            assert actual["pairs"] > 0
            strings = source["generation_texts"][group]
            previous = source["original_validation"][group]
            assert set(strings) == set(MODELS) and digest(strings,encode) == previous["generation_sha256"]
            generation = {}
            for model in MODELS:
                assert len(strings[model]) == len(old["generation"][model]) == 19
                generation[model] = []
                for draw,texts in enumerate(strings[model]):
                    assert digest(texts,encode) == previous["generation"][model][draw]["sha256"]
                    counts = accounting.measure(rows,texts,audit,budget)
                    check(counts,old["generation"][model][draw])
                    generation[model].append(counts)
            book[group] = dict(actual=actual,generation=generation,fold=old["fold"])
            texts_by_group[group] = strings
            validation[group] = dict(old_observed=old["observed"],
                old_generation=old["generation"],generation_sha256=previous["generation_sha256"],
                generation_hashes={model:[row["sha256"] for row in previous["generation"][model]] for model in MODELS})
            checkpoint(dict(stage="GROUP_INVENTORY_COMPLETE",view=view,group=group,cohorts=57))
        assessment = {model:accounting.infer(book,model,2231100+100000*vi,audit) for model in MODELS}
        for model,result in assessment.items():
            if result["status"] != "UNASSESSABLE":
                old = source["assessment"][model]["point"]
                assert abs(result["tests"]["gap"]["mean"]-old["raw_gap"]) < 1e-12
        views[view] = dict(frames=frames,book=book,generation_texts=texts_by_group,
                          original_validation=validation,assessment=assessment)
        checkpoint(dict(stage="VIEW_COMPLETE",view=view,primary_status=assessment["HURDLE_FRESH"]["status"]))
        budget()
    assert digest(projection,encode) == fingerprint
    return dict(outcome=accounting.verdict(views),views=views,source_role="DERIVED_E2230_TRAIN_PAGE_INVENTORY",
                original_source_role=archive["source_role"],original_parent_outcome=archive["outcome"],
                source_policy_counts=archive["source_policy_counts"],protected_access=False,
                raw_frames_preserved=True,original_MS_first_words_omitted=True,
                new_fit_parameters=0,new_generations=0,new_word_or_class_definitions=0,
                original_19cohorts_groups_widths_pages_and_policies_preserved=True,
                original_generator_or_parent_verdicts_regraded=False,
                old_parent_body_raw_protected_image_external_admissions=0,
                complete_page_word_identities_and_counts_supplied=True,
                reference_scope="RETAINED_PAGE_X_ORIGINAL_WORD_WIDTH",
                empirical_diagnostic_only=True,pristine_confirmation=False)
