"""Rebuild fits, forecasts and selected generation from current output alone."""
from collections import Counter
from math import fsum, isfinite, log
from pathlib import Path
from random import Random
from types import SimpleNamespace
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2221 as run
from tools import E2220_verify as offset_verifier
from tools.E2206_independent import Law
from tools.E2212_verify import extent_tables

ALPHABET = run.core.reference.ALPHABET


class LiteralMemory:
    """Recompute eligible complete occurrences from absolute saved start addresses."""

    def __init__(self):
        self.history = []
        self.total = 0

    def observe(self, word, separator):
        self.history.append((self.total, word))
        self.total += len(word)+int(separator)

    def word_counts(self, width):
        cutoff = self.total-512
        return Counter(word for start,word in self.history
                       if start >= cutoff and len(word) == width)


def literal_words(records, prior, stock, compiled, index, offset,
                  weights=None, seed=None):
    """Update dense event counts and literal donor addresses independently."""
    simple = SimpleNamespace(p=prior, start=len(ALPHABET), alphabet=ALPHABET,
                             index={char:i for i,char in enumerate(ALPHABET)})
    rng = Random(seed)
    page = None
    trace, texts = [], []
    channels = [0,0,0]
    fallbacks = attempts = complements = unknown = 0
    expected = []
    for record in records:
        if record["page"] != page:
            counts = np.zeros_like(prior, dtype=np.int64)
            rows = run.study.fresh_model.WordRows(simple, True)
            memory = LiteralMemory()
            page = record["page"]
        first = second = len(ALPHABET)
        words = record["text"].split(" ")
        generated = []
        for position, observed in enumerate(words):
            rows.p = (20*prior+counts)/(20+counts.sum(axis=2,keepdims=True))
            rows.a, rows.b = first, second
            fresh = run.study.fresh_model.WordKernel(rows, compiled, len(observed), True)
            kernel = run.study.model.ReuseKernel(fresh, memory, index, True)
            probability = fresh.adjusted(offset)[0]
            if weights is None:
                word = observed
                vector = kernel.component_logs(word, offset)
                trace.append(dict(locus=record["locus"], position=position,
                    unknown=word not in stock, unknown_probability=probability,
                    components=[float(value) if isfinite(value) else None for value in vector]))
            else:
                sampled = kernel.draw(offset, weights, rng)
                word = sampled["word"]
                generated.append(word)
                expected.append(probability)
                channels[sampled["channel"]] += 1
                fallbacks += sampled["fallback"]
                attempts += sampled["base_attempts"]
                complements += sampled["positive_complement"]
                unknown += word not in stock
            path = [first,second]+[simple.index[char] for char in word]+[26]
            np.add.at(counts, (path[:-2],path[1:-1],path[2:]), 1)
            first,second = path[-2:]
            memory.observe(word, position+1 < len(words))
        if weights is not None:
            texts.append(" ".join(generated))
    if weights is None:
        return trace
    return dict(texts=texts, generated_unfamiliar=unknown, expected_unfamiliar=fsum(expected),
                channel_counts=channels, empty_channel_fallbacks=fallbacks,
                base_attempts=attempts, positive_complement_fallbacks=complements)


def verify(directory, owned=False):
    started = time.monotonic()
    receipts = []
    for phase in ("producer","auditor"):
        receipt = run.load(directory+"/"+phase+"_complete.json")
        assert receipt["status"] == ("COMPLETE" if phase == "producer" else "AUDIT_PASS")
        assert all(run.files.digest(ROOT/path) == digest for path,digest in receipt["outputs"].items())
        journal = run.load(directory+"/"+phase+"_source_journal.json")
        assert receipt["sources_consumed"] == [journal["path"]]
        assert journal["sha256"] == (run.OWNED_SHA if owned else next(iter(run.SOURCE.values())))
        assert journal["role"] == ("OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2220_ALL_TRAIN_FRAMES")
        assert 0 < receipt["seconds"] < run.HARD_SECONDS
        receipts.append(receipt)
    assert receipts[0]["freeze_commit"] == receipts[1]["freeze_commit"]
    def output(path, phase=0):
        return run.read_archive(path, receipts[phase]["outputs"][path])
    result = output(directory+"/producer.json.gz")
    run.base.compare(result, output(directory+"/auditor_candidate.json.gz",1))
    tables = output(directory+"/producer_model_tables.json.gz")
    run.base.compare(tables, output(directory+"/auditor_model_tables.json.gz",1))
    expected_sha = run.previous.previous.OWNED_TABLE_SHA if owned else run.previous.previous.TABLE_SHA
    assert run.files.digest(ROOT/directory/"producer_model_tables.json.gz") == expected_sha
    assert result["original_table_reconstruction_sha256"] == expected_sha
    assert result["source_role"] == "DERIVED_E2220_ALL_TRAIN_FRAMES"
    assert result["input_container_role"] == "DERIVED_E2218_ALL_TRAIN_FRAMES"
    assert result["protected_access"] is False
    assert result["offset_changes"] == result["base_model_parameter_changes"] == result["query_refits"] == 0
    if owned:
        packet = run.load(directory+"/invented_layout.json")
        split,folds = packet["split"],packet["folds"]
    else:
        split,folds = run.schema.markers.aligned.edit.coverage.setup.layout_metadata()
    run.schema.projected(result,split,folds,owned)
    maximum = [0.,""]
    components = {}
    ntables = nreserve = nwords = nrecords = cohorts = replays = widths = 0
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
            counts = Counter(len(word) for row in fitting for word in row["text"].split(" "))
            stock = {word for row in fitting for word in row["text"].split(" ")}
            rho,_,partition,moment,local = extent_tables(counts,len(fitting))
            table = tables[view][str(held)]
            assert np.max(abs(prior-np.array(table["spelling"]))) < 1e-12
            assert table["stock"] == sorted(stock) and table["rho"] == rho
            assert table["widths"] == [[width,count] for width,count in sorted(counts.items())]
            for name,values in (("partition",partition),("count_moment",moment),("local_expected",local)):
                assert np.max(abs(values[1:]/np.array(table[name])[1:]-1)) < 1e-9
            info = data["base_fits"][str(held)]
            assert info["model_training_sha256"] == run.base.digest([row["text"]+" " for row in fitting])
            assert info["fitting_sha256"] == run.base.digest(fitting)
            assert info["calibration_sha256"] == run.base.digest(reserved)
            compiled = run.study.fresh_model.compile_stock(stock,ALPHABET)
            offset = offset_verifier.literal_trace(reserved,prior,stock,compiled,None,reserve=True)
            maximum = run.base.compare(offset,data["calibration_fits"][str(held)],
                                       view+".offset."+str(held),maximum)
            assert offset["status"] == "FINITE_OFFSET" and offset["support"]["passes"]
            index = run.study.model.MutationIndex(stock,ALPHABET,True)
            traced = literal_words(reserved,prior,stock,compiled,index,offset["offset"])
            totals = Counter()
            for record in reserved:
                totals[record["group"]] += len(record["text"].split(" "))
            group_lookup = {record["locus"]:record["group"] for record in reserved}
            cases = [dict(weight=1000/totals[group_lookup[row["locus"]]]) for row in traced]
            mixtures = run.study.model.fit_mixtures(cases,[run.decoded(row["components"]) for row in traced])
            fitted = dict(support=dict(words=sum(totals.values()),groups=len(totals),passes=True),
                equal_group_word_denominators=dict(totals),records_sha256=run.base.digest(reserved),
                trace=traced,models=mixtures)
            assert sum(totals.values()) >= 200 and len(totals) >= 6
            maximum = run.base.compare(fitted,data["reuse_fits"][str(held)],
                                       view+".reuse."+str(held),maximum)
            components[view][held] = prior,stock,compiled,index,offset["offset"],mixtures
            ntables += 1
            nreserve += len(traced)
    summaries = {}
    for vi,view in enumerate(run.VIEWS):
        data = result["views"][view]
        frames = data["frames"]
        rebuilt = {}
        for gi,group in enumerate(sorted(data["ledger"])):
            saved = data["ledger"][group]
            indices = [i for i,row in enumerate(frames) if row["group"] == group]
            assert indices == saved["record_indices"]
            records = [frames[i] for i in indices]
            prior,stock,compiled,index,offset,mixtures = components[view][records[0]["fold"]]
            traced = literal_words(records,prior,stock,compiled,index,offset)
            lookup = {row["locus"]:i for i,row in zip(indices,records,strict=True)}
            words = []
            for row in traced:
                vector = run.decoded(row["components"])
                scores = [run.study.model.log_mixture(vector,mixtures[name]["weights"])/log(2)
                          for name in run.MODELS]
                words.append(dict(row,record_index=lookup[row["locus"]],scores=scores))
            maximum = run.base.compare(words,saved["words"],view+"."+group+".words",maximum)
            assert saved["maximum_original_class_and_base_score_delta"] < 1e-8
            observed = run.base.moments(records,[row["text"] for row in records],stock,True)
            assert observed == saved["observed"]
            strings = output(directory+"/generation/producer/"+saved["generation_key"]+".json.gz")
            assert strings == output(directory+"/generation/auditor/"+saved["generation_key"]+".json.gz",1)
            assert run.base.digest(strings) == saved["generation_sha256"]
            assert set(strings) == set(run.MODELS)
            for mi,name in enumerate(run.MODELS):
                assert len(strings[name]) == 19
                for draw,text in enumerate(strings[name]):
                    texts = text.split("\n")
                    assert len(texts) == len(records)
                    for record,value in zip(records,texts,strict=True):
                        assert list(map(len,value.split(" "))) == list(map(len,record["text"].split(" ")))
                        widths += 1
                    cell = saved["generation"][name][draw]
                    moments = run.base.moments(records,texts,stock,True)
                    assert moments == cell["moments"] and run.base.digest(text) == cell["sha256"]
                    assert moments[2] == cell["generated_unfamiliar"]
                    assert sum(cell["channel_counts"]) == moments[1]
                    if draw == (gi+mi)%19:
                        generated = literal_words(records,prior,stock,compiled,index,offset,
                            mixtures[name]["weights"],saved["seed"]+100*mi+draw)
                        assert generated.pop("texts") == texts
                        maximum = run.base.compare(dict(generated,moments=moments,sha256=run.base.digest(text)),
                            cell,view+"."+group+"."+name+"."+str(draw),maximum)
                        replays += 1
                    cohorts += 1
            panels = run.score_panels(words)
            for name,value in panels.items():
                maximum = run.base.compare(value,saved[name],view+"."+group+"."+name,maximum)
            rebuilt[group] = dict(saved,**panels,words=words,observed=observed)
            nwords += len(words)
            nrecords += len(records)
            assert time.monotonic()-started < run.HARD_SECONDS
        assessment = run.assess(rebuilt,vi,True)
        maximum = run.base.compare(assessment,data["assessment"],view+".assessment",maximum)
        summaries[view] = dict(assessment=assessment)
    assert run.verdict(summaries) == result["outcome"]
    package = sum(path.stat().st_size for path in (ROOT/directory).rglob("*") if path.is_file())
    assert package < 128*1024**2
    proof = dict(status="PASS", outcome=result["outcome"], seconds=time.monotonic()-started,
        independent_fitting_tables=ntables,reserve_word_events=nreserve,query_word_events=nwords,
        query_records=nrecords,cohorts_recounted=cohorts,literal_cohorts_replayed=replays,
        replay_rule="draw=(sorted_group_index+model_index)%19",record_width_vector_checks=widths,
        maximum_delta=maximum,literal_dense_counts_and_absolute_history=True,
        original_input_archive_reads=0,original_table_and_generation_body_reads=0,
        protected_payload_reads=0,main_uncompressed_bytes=len(run.files.encode(result)),
        tables_uncompressed_bytes=len(run.files.encode(tables)),package_bytes=package,
        assessment=summaries,receipts=receipts)
    run.write(directory+"/independent_verification.json",proof)
    print({key:value for key,value in proof.items() if key not in ("assessment","receipts")})


if __name__ == "__main__":
    verify(sys.argv[1],"/owned/" in sys.argv[1])
