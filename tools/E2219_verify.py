"""Reconstruct the saved historical study from newly emitted frames and counters."""
from collections import Counter, defaultdict
from math import fsum, log
from pathlib import Path
from types import SimpleNamespace
import gc
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2219 as run
from src.statistics import stopped_word_stock as direct
from src.statistics.counter_word_rows import CounterWordRows


def independent_prior(texts, alphabet):
    index = {char: i for i, char in enumerate(alphabet)}
    start = len(alphabet)
    total, mono, tri = Counter(), defaultdict(Counter), defaultdict(Counter)
    for text in texts:
        a = b = start
        for char in text:
            c = index[char]
            total[c] += 1
            mono[b][c] += 1
            tri[a, b][c] += 1
            a, b = b, c
    symbols = sum(total.values())
    background = np.array([(total[c]+1)/(symbols+start) for c in range(start)])
    first = np.array([(20*background + np.array([mono[b][c] for c in range(start)])) /
                      (20+sum(mono[b].values())) for b in range(start+1)])
    totals = np.zeros((start+1, start+1), dtype=np.int64)
    p = np.broadcast_to(20*first, (start+1, start+1, start)).copy()
    triples = []
    for (a, b), counts in sorted(tri.items()):
        totals[a, b] = sum(counts.values())
        for c, count in sorted(counts.items()):
            p[a, b, c] += count
            triples.append((a, b, c, count))
    p /= (20+totals[:, :, None])
    ta, tb, tc, tn = (np.array(column, dtype=np.intp) for column in zip(*triples, strict=True))
    table = dict(alphabet=list(alphabet), symbols=symbols,
        unigram=[total[c] for c in range(start)],
        mono=[[b, sorted(counts.items())] for b, counts in sorted(mono.items()) if counts],
        tri=[[a,b,sorted(counts.items())] for (a,b),counts in sorted(tri.items())])
    return SimpleNamespace(alphabet=tuple(alphabet), index=index, start=start, count=symbols,
        first_rows=first, p=p, triple_a=ta, triple_b=tb, triple_c=tc,
        triple_counts=tn, triple_totals=totals), table


def verify(directory, owned=False):
    started = time.monotonic()
    receipts = {}
    for phase in ("producer", "auditor"):
        receipt = run.load(directory+"/"+phase+"_complete.json")
        assert receipt["status"] == ("COMPLETE" if phase == "producer" else "AUDIT_PASS")
        assert all(run.files.digest(ROOT/name) == digest for name, digest in receipt["outputs"].items())
        receipts[phase] = receipt
    assert receipts["producer"]["freeze_commit"] == receipts["auditor"]["freeze_commit"]
    path = directory+"/producer.json.gz"
    result = run.read_archive(path, receipts["producer"]["outputs"][path])
    assert result["source_role"] == "DERIVED_E2209_HISTORICAL_PAIRED_FRAMES"
    assert result["input_container_role"] == "DERIVED_E2198_HISTORICAL_PAIRED_FRAMES"
    assert result["original_paired_source_frames_preserved"] is True
    assert result["first_source_words_omitted"] is True and result["protected_access"] is False
    frames, original_alphabet = run.historical.projected(dict(result, alphabet=result["original_alphabet"]), owned)
    alphabet = tuple(char for char in original_alphabet if char != " ") + (" ",)
    assert list(alphabet) == result["model_alphabet"]
    table_path = directory+"/producer_model_tables.json.gz"
    tables = run.read_archive(table_path, receipts["producer"]["outputs"][table_path], run.TABLE_BYTES)
    book = {page: dict(forms={}) for page in frames}
    word_events = dense_checks = table_checks = 0
    maximum = [0., ""]
    for fold in range(5):
        fitting_pages = sorted(page for page, rows in frames.items()
                               if rows[0]["fold"] not in (fold, (fold+1)%5))
        held_pages = sorted(page for page, rows in frames.items() if rows[0]["fold"] == fold)
        assert fitting_pages and held_pages and not set(fitting_pages) & set(held_pages)
        for form_index, form in enumerate(run.study.FORMS):
            original = [" ".join(pair[form_index] for pair in row["words"])
                        for page in fitting_pages for row in frames[page]]
            texts = [text+" " for text in original]
            stock = {word for text in original for word in text.split(" ")}
            prior, table = independent_prior(texts, alphabet)
            # JSON containers use lists for the exported integer pairs.
            table = run.json.loads(run.files.encode(table))
            run.compare(table, tables[str(fold)][form])
            table_checks += 1
            info = dict(train=fitting_pages, held=held_pages, reserve=(fold+1)%5,
                original_input_sha256=run.study.digest(original), model_input_sha256=run.study.digest(texts),
                stock_sha256=run.study.digest(sorted(stock)), stock_size=len(stock),
                original_symbols=sum(map(len,original)), added_final_EOS_events=len(original),
                model_symbols=prior.count, records=len(original))
            run.compare(info, result["fits"][str(fold)][form])
            compiled = direct.compile_stock(stock, alphabet)
            for page in held_pages:
                rows = CounterWordRows(prior)
                events = []
                projection = 0.
                for record in frames[page]:
                    rows.reset_context()
                    for offset, pair in enumerate(record["words"]):
                        word = pair[form_index]
                        probability, normalizer, correction = direct.unfamiliar_probability(
                            rows, compiled, len(word), False)
                        if not events:
                            dense = direct.forward_normalizer(rows, len(word))
                            assert abs(dense-normalizer) < 1e-8
                            dense_checks += 1
                        score = direct.word_log_probability(rows, word, normalizer)/log(2)
                        events.append([record["order"], offset, word not in stock, probability, score])
                        projection = max(projection, correction)
                        rows.observe_word(word)
                traced = dict(events=events, maximum_probability_projection=projection,
                    words=len(events), observed_unfamiliar=sum(event[2] for event in events),
                    expected_unfamiliar=fsum(event[3] for event in events),
                    log2_probability=fsum(event[4] for event in events))
                maximum = run.compare(traced, result["ledger"][page]["forms"][form],
                                      page+"."+form, maximum)
                book[page]["forms"][form] = traced
                word_events += len(events)
                assert time.monotonic()-started < run.HARD_SECONDS
                assert run.files.working_set() < 768*1024**2
            del prior, compiled, rows
            gc.collect()
    for page, records in frames.items():
        count = 0
        values = []
        event_index = 0
        facs, dipl = (book[page]["forms"][form]["events"] for form in run.study.FORMS)
        for record in records:
            for pair in record["words"]:
                if len(pair[0]) == len(pair[1]):
                    count += 1
                    values.append((int(dipl[event_index][2])-dipl[event_index][3]) -
                                  (int(facs[event_index][2])-facs[event_index][3]))
                event_index += 1
        book[page]["same_width"] = dict(words=count, expanded_minus_written_residual_sum=fsum(values))
    maximum = run.compare(book, result["ledger"], "ledger", maximum)
    assessment = run.analysis.assess(book, True)
    maximum = run.compare(assessment, result["assessment"], "assessment", maximum)
    assert result["outcome"] == run.analysis.verdict(assessment)
    package = sum(path.stat().st_size for path in (ROOT/directory).rglob("*") if path.is_file())
    assert package < run.PACKAGE_BYTES
    proof = dict(status="PASS", outcome=result["outcome"], seconds=time.monotonic()-started,
        records=sum(len(rows) for rows in frames.values()), paired_words=word_events//2,
        independent_word_events=word_events, independently_rebuilt_tables=table_checks,
        dense_first_word_normalizer_checks=dense_checks, maximum_delta=maximum,
        main_uncompressed_bytes=len(run.files.encode(result)),
        tables_uncompressed_bytes=len(run.files.encode(tables)), package_bytes=package,
        original_input_archive_reads=0, original_source_archive_reads=0,
        original_table_body_reads=0, original_generation_sidecar_body_reads=0,
        new_output_historical_text_reconstructed=True, protected_payload_reads=0,
        literal_Counter_fitting_and_page_histories_rebuilt=True, assessment=assessment,
        receipts=receipts)
    run.write(directory+"/independent_verification.json", proof)
    print({key:value for key,value in proof.items() if key not in ("assessment", "receipts")})


if __name__ == "__main__":
    verify(sys.argv[1], "/owned/" in sys.argv[1])
