"""Independent counts and literal-prefix verification of new frequency production."""
from collections import Counter
from math import fsum, isfinite, log
from pathlib import Path
from random import Random
from types import SimpleNamespace
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2222 as run
from tools import E2221_verify as reference_verifier
from tools import E2220_verify as offset_verifier
from tools.E2206_independent import Law
from tools.E2212_verify import extent_tables

ALPHABET = run.core.reference.ALPHABET


def literal(records, prior, index, offset, reference_models=None, weights=None, seed=None):
    """Use dense prefix event counts and independently grouped empirical counts."""
    simple = SimpleNamespace(p=prior,start=len(ALPHABET),alphabet=ALPHABET,
                             index={char:i for i,char in enumerate(ALPHABET)})
    totals,groups = {},{}
    for word,count in index.counts.items():
        width = len(word)
        totals[width] = totals.get(width,0)+count
        groups.setdefault(width,[]).append(word)
    for words in groups.values():
        words.sort()
    mutation = run.previous.study.model.MutationIndex(index.stock,ALPHABET,True)
    rng = Random(seed)
    page = None
    traced,texts = [],[]
    expected = []
    channels = [0,0,0]
    unknown_count = fallbacks = attempts = complements = 0
    for record in records:
        if record["page"] != page:
            counts = np.zeros_like(prior,dtype=np.int64)
            rows = run.study.fresh_model.WordRows(simple,True)
            memory = reference_verifier.LiteralMemory()
            page = record["page"]
        first = second = len(ALPHABET)
        words = record["text"].split(" ")
        generated = []
        for position,observed in enumerate(words):
            rows.p = (20*prior+counts)/(20+counts.sum(axis=2,keepdims=True))
            rows.a,rows.b = first,second
            fresh = run.study.fresh_model.WordKernel(rows,index.compiled,len(observed),True)
            probability,normalizer = fresh.adjusted(offset)
            if weights is None:
                word = observed
                fresh_log = fresh.log_probability(word,index.stock,offset)
                empirical = fresh_log
                if word in index.stock:
                    empirical = fresh.log_known-normalizer+log(index.counts[word])-log(totals[len(word)])
                row = dict(locus=record["locus"],position=position,unknown=word not in index.stock,
                    unknown_probability=probability,components=[fresh_log,None,empirical])
                if reference_models is not None:
                    kernel = run.previous.study.model.ReuseKernel(fresh,memory,mutation,True)
                    vector = kernel.component_logs(word,offset)
                    row["reference_components"] = [
                        float(value) if isfinite(value) else None for value in vector]
                    row["reference_scores"] = [
                        run.previous.study.model.log_mixture(vector,reference_models[name]["weights"])/log(2)
                        for name in run.previous.MODELS]
                traced.append(row)
            else:
                unknown = rng.random() < probability
                component = rng.choices(range(3),weights=weights,k=1)[0]
                fallback = component == 2 and (unknown or len(observed) not in groups)
                if component == 2 and not fallback:
                    options = groups[len(observed)]
                    word = rng.choices(options,weights=[index.counts[value] for value in options],k=1)[0]
                    tried,complement = 0,False
                else:
                    word,tried,complement = run.previous.study.model.conditional_fresh_draw(
                        fresh,unknown,index.stock,rng)
                assert (word not in index.stock) == unknown
                generated.append(word)
                expected.append(probability)
                channels[component] += 1
                unknown_count += unknown
                fallbacks += fallback
                attempts += tried
                complements += complement
            path = [first,second]+[simple.index[char] for char in word]+[26]
            np.add.at(counts,(path[:-2],path[1:-1],path[2:]),1)
            first,second = path[-2:]
            memory.observe(word,position+1 < len(words))
        if weights is not None:
            texts.append(" ".join(generated))
    if weights is None:
        return traced
    return dict(texts=texts,generated_unfamiliar=unknown_count,expected_unfamiliar=fsum(expected),
                channel_counts=channels,unsupported_class_fallbacks=fallbacks,
                base_attempts=attempts,positive_complement_fallbacks=complements)


def verify(directory,owned=False):
    started = time.monotonic()
    receipts = []
    for phase in ("producer","auditor"):
        receipt = run.load(directory+"/"+phase+"_complete.json")
        assert receipt["status"] == ("COMPLETE" if phase == "producer" else "AUDIT_PASS")
        assert all(run.files.digest(ROOT/path) == digest for path,digest in receipt["outputs"].items())
        journal = run.load(directory+"/"+phase+"_source_journal.json")
        assert receipt["sources_consumed"] == [journal["path"]]
        assert journal["sha256"] == (run.OWNED_SHA if owned else next(iter(run.SOURCE.values())))
        assert journal["role"] == ("OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2221_ALL_TRAIN_FRAMES")
        assert 0 < receipt["seconds"] < run.HARD_SECONDS
        receipts.append(receipt)
    assert receipts[0]["freeze_commit"] == receipts[1]["freeze_commit"]
    def output(path,phase=0):
        return run.read_archive(path,receipts[phase]["outputs"][path])
    result = output(directory+"/producer.json.gz")
    run.base.compare(result,output(directory+"/auditor_candidate.json.gz",1))
    tables = output(directory+"/producer_model_tables.json.gz")
    run.base.compare(tables,output(directory+"/auditor_model_tables.json.gz",1))
    expected_sha = (run.previous.previous.previous.OWNED_TABLE_SHA if owned else
                    run.previous.previous.previous.TABLE_SHA)
    assert run.files.digest(ROOT/directory/"producer_model_tables.json.gz") == expected_sha
    assert result["original_table_reconstruction_sha256"] == expected_sha
    assert result["source_role"] == "DERIVED_E2221_ALL_TRAIN_FRAMES"
    assert result["input_container_role"] == "DERIVED_E2220_ALL_TRAIN_FRAMES"
    assert result["protected_access"] is False
    assert result["offset_changes"] == result["base_model_parameter_changes"] == result["query_refits"] == 0
    assert result["frequency_query_updates"] == 0 and result["query_word_donor_cache"] is False
    if owned:
        layout = run.load(directory+"/invented_layout.json")
        split,folds = layout["split"],layout["folds"]
    else:
        split,folds = run.schema.markers.aligned.edit.coverage.setup.layout_metadata()
    run.schema.projected(result,split,folds,owned)
    maximum = [0.,""]
    components = {}
    ntables = nreserve = nwords = nrecords = cohorts = replays = widths = fixed_cohorts = 0
    for view in run.VIEWS:
        data = result["views"][view]
        frames = data["frames"]
        components[view] = {}
        for held in range(5):
            fitting = [row for row in frames if row["fold"] not in (held,(held+1)%5)]
            reserved = [row for row in frames if row["fold"] == (held+1)%5]
            counted = Law([row["text"]+" " for row in fitting],ALPHABET)
            prior = np.array([[counted.row(a,b) for b in range(counted.start+1)]
                              for a in range(counted.start+1)])
            lengths = Counter(len(word) for row in fitting for word in row["text"].split(" "))
            frequency_counts = {}
            for record in fitting:
                for word in record["text"].split(" "):
                    frequency_counts[word] = frequency_counts.get(word,0)+1
            index = run.study.model.FrequencyIndex(frequency_counts,ALPHABET)
            rho,_,partition,moment,local = extent_tables(lengths,len(fitting))
            table = tables[view][str(held)]
            assert np.max(abs(prior-np.array(table["spelling"]))) < 1e-12
            assert table["stock"] == sorted(index.stock) and table["rho"] == rho
            assert table["widths"] == [[width,count] for width,count in sorted(lengths.items())]
            for name,values in (("partition",partition),("count_moment",moment),("local_expected",local)):
                assert np.max(abs(values[1:]/np.array(table[name])[1:]-1)) < 1e-9
            info = data["base_fits"][str(held)]
            assert info["model_training_sha256"] == run.base.digest([row["text"]+" " for row in fitting])
            assert info["fitting_sha256"] == run.base.digest(fitting)
            assert info["calibration_sha256"] == run.base.digest(reserved)
            offset = offset_verifier.literal_trace(reserved,prior,index.stock,index.compiled,None,reserve=True)
            maximum = run.base.compare(offset,data["calibration_fits"][str(held)],
                                       view+".offset."+str(held),maximum)
            assert offset["status"] == "FINITE_OFFSET" and offset["support"]["passes"]
            traced = literal(reserved,prior,index,offset["offset"])
            totals = Counter()
            for row in reserved:
                totals[row["group"]] += len(row["text"].split(" "))
            lookup = {row["locus"]:row["group"] for row in reserved}
            cases = [dict(weight=1000/totals[lookup[row["locus"]]]) for row in traced]
            fit = run.study.model.fit_frequency(cases,[run.decoded(row["components"]) for row in traced])
            fit.update(support=dict(words=sum(totals.values()),groups=len(totals),passes=True),
                equal_group_word_denominators=dict(totals),trace=traced,
                records_sha256=run.base.digest(reserved),
                word_frequencies=[[word,count] for word,count in sorted(frequency_counts.items())],
                positive_frequency_cells=len(frequency_counts),
                conditional_frequency_degrees=len(frequency_counts)-len(lengths),
                fitting_records_sha256=run.base.digest(fitting))
            assert sum(totals.values()) >= 200 and len(totals) >= 6
            maximum = run.base.compare(fit,data["frequency_fits"][str(held)],
                                       view+".frequency."+str(held),maximum)
            reference = data["fixed_reference_fits"][str(held)]
            assert reference["records_sha256"] == run.base.digest(reserved)
            assert reference["support"]["passes"]
            components[view][held] = prior,index,offset["offset"],fit["weights"],reference["models"]
            ntables += 1
            nreserve += len(traced)
    summaries = {}
    for vi,view in enumerate(run.VIEWS):
        data = result["views"][view]
        frames = data["frames"]
        rebuilt,reference_book = {},{}
        for gi,group in enumerate(sorted(data["ledger"])):
            saved = data["ledger"][group]
            indices = [i for i,row in enumerate(frames) if row["group"] == group]
            assert indices == saved["record_indices"]
            records = [frames[i] for i in indices]
            prior,index,offset,weights,reference = components[view][records[0]["fold"]]
            traced = literal(records,prior,index,offset,reference)
            lookup = {record["locus"]:i for i,record in zip(indices,records,strict=True)}
            words = []
            for row,old in zip(traced,saved["words"],strict=True):
                assert (row["locus"],row["position"],row["unknown"]) == (
                    old["locus"],old["position"],old["unknown"])
                assert old["record_index"] == lookup[row["locus"]]
                maximum = run.base.compare(row["unknown_probability"],old["unknown_probability"],
                                           view+"."+group+".class_probability",maximum)
                vector = run.decoded(row["components"])
                score = run.study.model.log_mixture(vector,weights)/log(2)
                maximum = run.base.compare(row["reference_components"],old["components"],
                                           view+"."+group+".reference_components",maximum)
                maximum = run.base.compare(row["reference_scores"],old["scores"][:3],
                                           view+"."+group+".reference_scores",maximum)
                new = dict(old,frequency_components=row["components"],
                           scores=row["reference_scores"]+[score])
                maximum = run.base.compare(new,old,view+"."+group+".word",maximum)
                if row["unknown"]:
                    assert abs(score-row["reference_scores"][0]) < 1e-9
                words.append(new)
            assert saved["maximum_original_class_and_BASE_score_delta"] < 1e-8
            observed = run.base.moments(records,[row["text"] for row in records],index.stock,True)
            assert observed == saved["observed"]
            strings = output(directory+"/generation/producer/"+saved["generation_key"]+".json.gz")
            assert strings == output(directory+"/generation/auditor/"+saved["generation_key"]+".json.gz",1)
            assert len(strings) == 19 and run.base.digest(strings) == saved["generation_sha256"]
            assert saved["seed"] == 222200000+100000*vi+100*gi
            assert saved["reference_seed"] == 222100000+100000*vi+1000*gi
            for draw,text in enumerate(strings):
                texts = text.split("\n")
                assert len(texts) == len(records)
                for record,value in zip(records,texts,strict=True):
                    assert list(map(len,value.split(" "))) == list(map(len,record["text"].split(" ")))
                    widths += 1
                cell = saved["generation"]["FREQUENCY"][draw]
                moments = run.base.moments(records,texts,index.stock,True)
                assert cell["moments"] == moments and cell["sha256"] == run.base.digest(text)
                assert moments[2] == cell["generated_unfamiliar"]
                assert sum(cell["channel_counts"]) == moments[1] and cell["channel_counts"][1] == 0
                if draw == gi%19:
                    sampled = literal(records,prior,index,offset,weights=weights,seed=saved["seed"]+draw)
                    assert sampled.pop("texts") == texts
                    maximum = run.base.compare(dict(sampled,moments=moments,sha256=run.base.digest(text)),
                                               cell,view+"."+group+".cohort."+str(draw),maximum)
                    replays += 1
                cohorts += 1
            references = {name:saved["generation"][name] for name in run.previous.MODELS}
            assert run.base.digest(references) == saved["reference_generation_sha256"]
            assert all(len(cells) == 19 for cells in references.values())
            fixed_cohorts += sum(len(cells) for cells in references.values())
            panels = run.score_panels(words)
            for name,value in panels.items():
                maximum = run.base.compare(value,saved[name],view+"."+group+"."+name,maximum)
            rebuilt[group] = dict(saved,**panels,words=words,observed=observed)
            old_words = [dict(word,scores=word["scores"][:3]) for word in words]
            reference_book[group] = dict(saved,**run.previous.score_panels(old_words),
                                         words=old_words,generation=references)
            nwords += len(words)
            nrecords += len(records)
            assert time.monotonic()-started < run.HARD_SECONDS
        assessment = run.assess(rebuilt,vi,True)
        maximum = run.base.compare(assessment,data["assessment"],view+".assessment",maximum)
        original = run.previous.assess(reference_book,vi,True)
        maximum = run.base.compare(original,data["original_reference_assessment"],
                                   view+".fixed_reference_assessment",maximum)
        summaries[view] = dict(assessment=assessment)
    assert run.verdict(summaries) == result["outcome"]
    package = sum(path.stat().st_size for path in (ROOT/directory).rglob("*") if path.is_file())
    assert package < 128*1024**2
    proof = dict(status="PASS",outcome=result["outcome"],seconds=time.monotonic()-started,
        independent_fitting_tables=ntables,reserve_word_events=nreserve,query_word_events=nwords,
        query_records=nrecords,new_cohorts_recounted=cohorts,literal_new_cohorts_replayed=replays,
        fixed_reference_cohort_records_preserved=fixed_cohorts,record_width_vector_checks=widths,
        maximum_delta=maximum,dense_prefix_counts_and_manual_frequency_counts=True,
        unfamiliar_BASE_identity=True,reference_forecasts_and_assessments_rebuilt=True,
        original_input_archive_reads=0,old_table_generation_sidecar_body_reads=0,
        protected_payload_reads=0,main_uncompressed_bytes=len(run.files.encode(result)),
        tables_uncompressed_bytes=len(run.files.encode(tables)),package_bytes=package,
        assessment=summaries,receipts=receipts)
    run.write(directory+"/independent_verification.json",proof)
    print({key:value for key,value in proof.items() if key not in ("assessment","receipts")})


if __name__ == "__main__":
    verify(sys.argv[1],"/owned/" in sys.argv[1])
