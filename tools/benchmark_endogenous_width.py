"""Forecast full execution cost using only the existing invented full-size archive."""
from pathlib import Path
from random import Random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2215 as previous
from src.statistics import endogenous_width_words as model

OUT = "results/preparation/20261119_endogenous_width"
SOURCE = "results/E2215/owned/1795102386450865700/producer.json.gz"
SHA = "fe232ae1714aa3e75429a6c1b2ee85be8bbb00e993d44dfc2b315480740b29d3"


def score(records, prior, audit):
    page = None
    total = 0.
    for record in records:
        if record["page"] != page:
            rows = model.WordRows(prior, audit)
            page = record["page"]
        rows.reset_context()
        remaining = len(record["text"])
        for word in record["text"].split(" "):
            width, _ = model.width_log_probability(rows,len(word),remaining,audit)
            total += width+rows.probability_pair(word)[1]
            remaining -= len(word)+(len(word)<remaining)
        assert remaining == 0
    return total


def draw(records, prior, seed, audit):
    rng = Random(seed)
    page = None
    texts = []
    for record in records:
        if record["page"] != page:
            rows = model.WordRows(prior,audit)
            page = record["page"]
        rows.reset_context()
        remaining = len(record["text"])
        words = []
        while remaining:
            word = model.draw_word(rows,remaining,rng,audit)
            words.append(word)
            remaining -= len(word)+(len(word)<remaining)
        text = " ".join(words)
        assert len(text)==len(record["text"])
        texts.append(text)
    return texts


def main():
    archive=previous.read_archive(SOURCE,SHA)
    layout=previous.load("results/E2215/owned/1795102386450865700/invented_layout.json")
    frames=previous.schema.projected(archive,layout["split"],layout["folds"],True)
    components={view:previous.core.reconstruct(records)[0] for view,records in frames.items()}
    timings={}
    for audit in (False,True):
        start=time.monotonic()
        forecasts=0.
        for view, records in frames.items():
            for group in sorted({row["group"] for row in records}):
                members=[row for row in records if row["group"]==group]
                prior,_,_=components[view][members[0]["fold"]]
                forecasts+=score(members,prior,audit)
        score_seconds=time.monotonic()-start
        start=time.monotonic()
        digests=[]
        for vi,(view, records) in enumerate(frames.items()):
            for gi,group in enumerate(sorted({row["group"] for row in records})):
                members=[row for row in records if row["group"]==group]
                prior,_,_=components[view][members[0]["fold"]]
                texts=draw(members,prior,221600000+1000000*vi+10000*gi,audit)
                digests.append(previous.base.digest(texts))
        draw_seconds=time.monotonic()-start
        timings["auditor" if audit else "producer"]=dict(
            score_seconds=score_seconds,one_cohort_seconds=draw_seconds,
            raw_19_draw_forecast=score_seconds+19*draw_seconds,
            conservative_forecast=1.5*(score_seconds+19*draw_seconds)+30,
            forecast_sum=forecasts,generation_digests=digests)
    previous.base.compare(timings["producer"]["forecast_sum"],timings["auditor"]["forecast_sum"])
    assert timings["producer"]["generation_digests"]==timings["auditor"]["generation_digests"]
    maximum=max(cell["conservative_forecast"] for cell in timings.values())
    proof=dict(status="ADMIT" if maximum<1800 else "PARK_COST",timings=timings,
               actual_payload_reads=0,protected_payload_reads=0,
               owned_source=SOURCE,owned_sha256=SHA,seconds_cap=1800)
    previous.write(OUT+"/cost_forecast.json",proof)
    print(proof)


if __name__=="__main__":
    main()
