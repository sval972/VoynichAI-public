"""Practice-only source consumption, seed and omission checks on invented books."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

from src.statistics.campaign_books import observation, ordered_pages, seed_for
from tools import campaign_known_book, phase1_b3_books, b3_r02_measure
from tools.monitored_study_pass import run
from tools.phase1_b3_books import canonical, render
from tools.phase1_b3_practice import guard, SETTINGS

DEST = Path("tmp/b3_r02_units_02")


def digest(obj):
    return sha256(canonical(obj)).hexdigest()


def verify():
    rng = Random(611978)
    stock = {p["page"]: rng.choices(("marer", "pollur", "icant", "solor", "manum", "ravur"), k=900)
             for p in ordered_pages()}
    renderers = {}
    for family in ("plain", "abbreviate", "coordinate", "delete"):
        outputs = []
        for seed in (49121, 64200):
            book, details = render(family, SETTINGS[family], seed, stock, DEST, True)
            outputs.append(dict(seed=seed, book=digest([[p, i, w] for (p, i), w in book.items()]),
                                consumed=details["consumed"]))
        assert (outputs[0]["book"] == outputs[1]["book"]) == (family != "delete")
        renderers[family] = outputs
    observations = {}
    for witness in ("IT", "ZL"):
        partitions = {"original": [], "revised": []}
        def trace(which):
            def record(label, group):
                assert label == "uncertainty"
                value = seed_for(label, group)
                partitions[which].append((group, value % 4))
                return value
            return record
        # Both functions call their local seed_for at the formation of each
        # omission.  The wrapper delegates every call to the unchanged function.
        with patch.object(campaign_known_book, "seed_for", trace("original")), \
             patch.object(phase1_b3_books, "seed_for", trace("revised")):
            original = phase1_b3_books.measures(book, witness)
        calls = []
        def trace_universe(label, group):
            value = seed_for(label, group)
            calls.append((group,value % 4))
            return value
        with patch.object(b3_r02_measure, "seed_for", trace_universe):
            rewritten, group_record = b3_r02_measure.profiles(book, witness)
        assert canonical(original) == canonical(rewritten)
        new_blocks = dict(calls)
        rows, openings = observation(book, witness)
        universe = {r["group"] for r in rows}
        report = {}
        for which, calls in partitions.items():
            assert len(calls) % 4 == 0 and calls
            width = len(calls) // 4
            blocks = [calls[i*width:(i+1)*width] for i in range(4)]
            assert all(len(dict(b)) == width for b in blocks)
            report[which] = [sorted(g for g, block in b if block == i) for i, b in enumerate(blocks)]
        assert report["original"] == [sorted(g for g,v in new_blocks.items() if v==i) for i in range(4)]
        observations[witness] = dict(legacy_omitted=report, row_groups=len(universe), groups=group_record,
            profile_sha256=digest(original), revised_profile_sha256=digest(rewritten),
            opening_groups=len({o["group"] for o in openings}), common_partition_checked=True)
    return dict(renderers=renderers, observations=observations, python=sys.version)


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    guard(DEST)
    run(DEST, "units", verify, cpu_cap=150)
