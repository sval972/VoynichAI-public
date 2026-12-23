"""Preserve the frozen TRAIN frames, stocks and cohorts for pair accounting."""
from hashlib import sha256

from tools import pair_class_accounting as accounting

MODELS, VIEWS = accounting.MODELS, accounting.VIEWS


def digest(value, encode):
    return sha256(encode(value)).hexdigest()


def check_counts(counted, old):
    assert [counted["records"], counted["words"], counted["unfamiliar"],
            counted["all_pairs"], counted["near_pairs"]] == [old[i] for i in (0,1,2,3,5)]


def project(metadata, models, split, folds, owned, encode):
    assert metadata["source_role"] == "DERIVED_E2225_NATIVE_TRAIN_FRAMES"
    assert metadata["protected_access"] is False and metadata["query_refits"] == 0
    assert metadata["raw_frames_preserved"] is True
    assert metadata["original_MS_first_words_omitted"] is True
    assert metadata["supplied_counts_widths_layout_alphabet"] is True
    assert metadata["unseen_fitting_fold_preserved"] is True
    original = models["original_models"]
    assert original["role"] == "FROZEN_TRAIN_MODEL_DEFINITION"
    assert original["protected_data_in_model_definitions"] is False
    assert original["new_fit_parameters"] == original["new_rates"] == 0
    assert original["alphabet"] == list("abcdefghijklmnopqrstuvwxyz ")
    if not owned:
        assert original["original_native_block_sha256"] == "213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2"
    stocks, definitions = {}, {}
    for vi, view in enumerate(VIEWS):
        records = metadata["views"][view]["frames"]
        assert len(records) == (682,1575)[vi]
        assert sum(len(row["text"].split(" ")) for row in records) == (5000,12676)[vi]
        assert len({row["locus"] for row in records}) == len(records)
        groups = {row["group"] for row in records}
        assert len(groups) == ((45 if owned else 43),45)[vi]
        assert groups == set(metadata["views"][view]["ledger"])
        for row in records:
            group = row["group"]
            assert split[group]["split"] == "train" and row["page"] in split[group]["pages"]
            assert row["fold"] == folds[group]
            assert row["text"] and not row["text"].startswith(" ") and not row["text"].endswith(" ")
            assert "  " not in row["text"] and set(row["text"]) <= set(original["alphabet"])
            words, indices = row["text"].split(" "), row["source_word_indices"]
            assert len(words) == len(indices) and indices == sorted(set(indices)) and min(indices) >= 1
        stocks[view], definitions[view] = {}, {}
        for held in range(5):
            key = str(held)
            definition = original["views"][view][key]
            fitting = [row for row in records if row["fold"] not in (held,(held+1)%5)]
            stock = frozenset(word for row in fitting for word in row["text"].split(" "))
            assert stock == frozenset(definition["stock"]) and len(stock) == len(definition["stock"])
            assert digest(sorted(stock),encode) == definition["original_stock_sha256"]
            assert digest([row["text"]+" " for row in fitting],encode) == definition["original_model_input_sha256"]
            info = metadata["views"][view]["base_fits"][key]
            assert info["stock_sha256"] == definition["original_stock_sha256"]
            assert info["model_training_sha256"] == definition["original_model_input_sha256"]
            assert sorted({row["group"] for row in fitting}) == definition["train_groups"]
            stocks[view][key] = stock
            definitions[view][key] = {field:definition[field] for field in (
                "stock","original_stock_sha256","original_model_input_sha256",
                "train_groups","reserve_groups","held_train_groups")}
    return stocks, definitions


def evaluate(sources, split, folds, audit, owned, read, encode, checkpoint, seal, budget):
    main_path = next(path for path in sources if path.endswith("/producer.json.gz"))
    model_path = next(path for path in sources if path.endswith("/producer_models.json.gz"))
    metadata, models = read(main_path), read(model_path)
    stocks, definitions = project(metadata,models,split,folds,owned,encode)
    stock_packet = dict(definitions=definitions, source_role="FROZEN_E2228_STOCK_PROJECTION",
                        fitting_stock_changes=0, new_fit_parameters=0,
                        frame_digests={view:digest(metadata["views"][view]["frames"],encode) for view in VIEWS})
    seal(stock_packet)
    sealed_hash = digest(stock_packet,encode)
    views, cohort_files = {}, {}
    for path in sources:
        if "/generation/" in path:
            parts = path.split("/")
            key = (parts[-2],parts[-1][:-len(".json.gz")])
            assert key not in cohort_files
            cohort_files[key] = path
    assert len(cohort_files) == (90 if owned else 88)
    for vi, view in enumerate(VIEWS):
        source = metadata["views"][view]
        frames = source["frames"]
        groups = sorted({row["group"] for row in frames})
        book, texts_by_group, original_validation = {}, {}, {}
        for group in groups:
            records = [row for row in frames if row["group"] == group]
            key = str(records[0]["fold"])
            assert all(row["fold"] == int(key) for row in records)
            stock = stocks[view][key]
            original = source["ledger"][group]
            assert original["fold"] == int(key)
            actual = [row["text"] for row in records]
            observed = accounting.pair_counts(actual,stock,audit)
            check_counts(observed,original["observed"])
            path = cohort_files[view,group]
            strings = read(path)
            assert set(strings) == set(MODELS)
            assert digest(strings,encode) == original["generation_sha256"]
            generation = {}
            for model in MODELS:
                assert len(strings[model]) == len(original["generation"][model]) == 19
                generation[model] = []
                for generated, previous in zip(strings[model],original["generation"][model],strict=True):
                    assert len(generated) == len(records)
                    assert [[len(w) for w in text.split(" ")] for text in generated] == [
                        [len(w) for w in text.split(" ")] for text in actual]
                    assert digest(generated,encode) == previous["sha256"]
                    counted = accounting.pair_counts(generated,stock,audit)
                    check_counts(counted,previous["moments"])
                    assert counted["unfamiliar"] == previous["generated_unfamiliar"]
                    generation[model].append(counted)
                budget()
            book[group] = dict(observed=observed,generation=generation,fold=int(key))
            texts_by_group[group] = strings
            original_validation[group] = dict(observed=original["observed"],
                generation=original["generation"],generation_sha256=original["generation_sha256"],
                old_generation_source=path,old_generation_file_sha256=sources[path])
            checkpoint(dict(stage="GROUP_COUNTED",view=view,group=group,cohorts=57))
        indices = accounting.draw_indices(len(groups),2230100+100000*vi)
        assessment = {model:accounting.infer(book,model,indices,audit,budget) for model in MODELS}
        for model in MODELS:
            if assessment[model]["status"] != "UNASSESSABLE":
                old = source["assessment"]["generation"][model]["tests"]["DISTINCT_PAIR"]
                assert abs(assessment[model]["point"]["observed"]-old["actual"]) < 1e-12
                assert abs(assessment[model]["point"]["generated"]-old["mean"]) < 1e-12
        views[view] = dict(frames=frames,stocks=definitions[view],book=book,
                          generation_texts=texts_by_group,original_validation=original_validation,
                          assessment=assessment,resample_indices=indices)
        checkpoint(dict(stage="VIEW_COMPLETE",view=view,
                        primary_status=assessment["HURDLE_FRESH"]["status"]))
    assert digest(stock_packet,encode) == sealed_hash
    return dict(outcome=accounting.verdict(views),views=views,
        source_role="DERIVED_E2228_TRAIN_PAIR_COMPOSITION",protected_access=False,
        original_source_role=metadata["source_role"],source_policy_counts=metadata["source_policy_counts"],
        original_outcome=metadata["outcome"],original_MS_first_words_omitted=True,
        raw_frames_preserved=True,fitting_stock_changes=0,new_fit_parameters=0,new_generations=0,
        original_groups_widths_cohorts_and_definitions_preserved=True,
        original_study_verdicts_regraded=False,
        pre_E2228_source_input_table_generation_body_admissions=0,
        source_file_count=len(sources),primary_model="HURDLE_FRESH",
        empirical_counterfactual_only=True,pristine_confirmation=False)
