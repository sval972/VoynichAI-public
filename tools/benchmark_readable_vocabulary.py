"""Bounded first-fold cost proof using the preserved invented historical archive."""
from hashlib import sha256
from math import fsum
from pathlib import Path
import gc
import gzip
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import readable_vocabulary as study
from tools import E2209 as historical
from tools.E2218 import files
from tools.E2211 import compare

SOURCE = "results/E2209/owned/1795082664994797700/producer.json.gz"
EXPECTED = "979c176831aecd94a16af2398456d2e601e24c9016c62b05185a3634367a1ffc"
OUT = "results/preparation/20261119_readable_vocabulary"


def main():
    started = time.monotonic()
    blob = (ROOT/SOURCE).read_bytes()
    assert sha256(blob).hexdigest() == EXPECTED
    archive = json.loads(gzip.decompress(blob))
    frames, original_alphabet = historical.projected(archive, True)
    alphabet = tuple(char for char in original_alphabet if char != " ") + (" ",)
    assert len(alphabet) <= 256
    words = sum(len(row["words"]) for rows in frames.values() for row in rows)
    sample_words = sum(len(row["words"]) for rows in frames.values()
                       if rows[0]["fold"] == 0 for row in rows)
    output = dict(source=SOURCE, source_sha256=EXPECTED, actual_payload_reads=0,
                  protected_payload_reads=0, alphabet=len(alphabet), words=words,
                  sample_words=sample_words, timings={}, peak_bytes=0)
    values = {}
    for audit in (False, True):
        phase = "auditor" if audit else "producer"
        start = time.monotonic()
        trace_seconds = 0.
        values[phase] = {}
        for form_index, form in enumerate(study.FORMS):
            prior, stock, info = study.fitting(frames, alphabet, 0, form_index, audit)
            compiled = study.model.compile_stock(stock, alphabet)
            before = time.monotonic()
            for page in sorted(info["held"]):
                trace = study.page_trace(frames[page], form_index, prior, stock, compiled, audit)
                values[phase][form, page] = trace
                output["peak_bytes"] = max(output["peak_bytes"], files.working_set())
                assert output["peak_bytes"] < 768*1024**2
                assert time.monotonic()-started < 600
            trace_seconds += time.monotonic()-before
            del prior, stock, compiled
            gc.collect()
        elapsed = time.monotonic()-start
        output["timings"][phase] = dict(sample_seconds=elapsed, trace_seconds=trace_seconds,
            conservative_full_seconds=1.5*(5*(elapsed-trace_seconds)+trace_seconds*words/sample_words)+30)
    maximum = [0., ""]
    for key, left in values["producer"].items():
        maximum = compare(left, values["auditor"][key], str(key), maximum)
    output["maximum_delta"] = maximum
    output["status"] = ("ADMIT_COST" if max(row["conservative_full_seconds"]
                        for row in output["timings"].values()) < 2400 else "PARK_COST")
    output["seconds"] = time.monotonic()-started
    target = ROOT/OUT
    target.mkdir(parents=True, exist_ok=True)
    (target/"cost_forecast.json").write_text(json.dumps(output, indent=2)+"\n")
    print(output)


if __name__ == "__main__":
    main()
