"""Pure fitting and actual-history accounting for paired historical word forms."""
from hashlib import sha256
from math import fsum, log

from src.statistics import factored_word_rows as model
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.stopped_word_stock import word_log_probability

FORMS = ("facs", "dipl")


def digest(value):
    from tools.E2198 import encode
    return sha256(encode(value)).hexdigest()


def fitting(frames, alphabet, fold, form_index, audit=False):
    train = {page for page, records in frames.items()
             if records[0]["fold"] not in (fold, (fold + 1) % 5)}
    held = {page for page, records in frames.items() if records[0]["fold"] == fold}
    assert train and held and not train & held
    original = [" ".join(pair[form_index] for pair in record["words"])
                for page in sorted(train) for record in frames[page]]
    stock = {word for text in original for word in text.split(" ")}
    texts = [text + " " for text in original]
    prior = model.FactoredPrior(texts, alphabet, audit)
    assert prior.count == sum(map(len, original)) + len(original)
    info = dict(train=sorted(train), held=sorted(held), reserve=(fold+1) % 5,
                original_input_sha256=digest(original), model_input_sha256=digest(texts),
                stock_sha256=digest(sorted(stock)), stock_size=len(stock),
                original_symbols=sum(map(len, original)), added_final_EOS_events=len(original),
                model_symbols=prior.count, records=len(original))
    return prior, stock, info


def page_trace(records, form_index, prior, stock, compiled, audit=False):
    rows = CounterWordRows(prior) if audit else model.FactoredWordRows(prior)
    events = []
    projection = 0.
    for record in records:
        rows.reset_context()
        for offset, pair in enumerate(record["words"]):
            word = pair[form_index]
            probability, normalizer, correction = model.unfamiliar_probability(
                rows, compiled, len(word), audit)
            score = word_log_probability(rows, word, normalizer) / log(2)
            # Target membership is recorded after its probability was calculated.
            events.append([record["order"], offset, word not in stock, probability, score])
            projection = max(projection, correction)
            rows.observe_word(word)
    assert len(events) == sum(len(record["words"]) for record in records)
    return dict(events=events, maximum_probability_projection=projection,
                words=len(events), observed_unfamiliar=sum(event[2] for event in events),
                expected_unfamiliar=fsum(event[3] for event in events),
                log2_probability=fsum(event[4] for event in events))
