"""Fixed crossed components of the qualified E2212 fresh word laws."""
from collections import Counter
from random import Random
from tools import E2212 as reference

model = reference.model


def reconstruct(records, audit=False):
    components = {}
    tables = {}
    for held in range(5):
        fitting = [row for row in records if row["fold"] not in (held, (held+1)%5)]
        texts = [row["text"]+" " for row in fitting]
        prior = reference.SignLaw(texts, reference.ALPHABET, audit)
        stock = {word for row in fitting for word in row["text"].split(" ")}
        counts = Counter(len(word) for row in fitting for word in row["text"].split(" "))
        widths = model.ExtentLaw(counts, len(fitting))
        components[held] = (prior, widths, stock)
        tables[str(held)] = dict(
            spelling=prior.p.tolist(),
            widths=[[length, count] for length, count in sorted(counts.items())],
            stock=sorted(stock), fitting_records=len(fitting), rho=widths.rho,
            partition=widths.partition.tolist(), count_moment=widths.count_moment.tolist(),
            local_expected=widths.local_expected.tolist())
    return components, tables


def draw(records, prior, widths, spelling, extent, seed, audit=False):
    rng = Random(seed)
    page = None
    texts = []
    for record in records:
        if record["page"] != page:
            rows = model.WordRows(prior, audit)
            page = record["page"]
        rows.reset_context()
        remaining = len(record["text"])
        words = []
        while remaining:
            length = widths.draw(remaining, extent, rng)
            words.append(rows.draw_word(length, spelling, rng))
            remaining -= length+(length < remaining)
        text = " ".join(words)
        assert len(text) == len(record["text"])
        texts.append(text)
    return texts
