# Working with the research archive

The [study index](STUDIES.md) links individual studies to available reports, protocols, programs, tests and numerical results. Numbers are historical identifiers. A high number does not imply a successful or independent experiment.

## Run an analysis on manuscript records

Use Python 3.13 from the root. No installation or network access is needed for these commands.

```sh
python replicate.py
python count_labels.py
python reproduce.py
python -m unittest test_reproduce test_replicate
python -m unittest discover -s tests -p test_positional_inventory.py
python -m unittest discover -s tests -p test_character_entropy.py
```

The first command reads [IT](corpus/IT.jsonl) and [ZL](corpus/ZL.jsonl) and calls the original [positional inventory](src/statistics/positional_inventory.py). It checks 14,251 tokens on 1,575 IT lines and 5,682 tokens on 682 ZL lines. For each reading it compares total, word-final and line-final counts for m, r and n against [six reference rows](data/positions.csv) from the [E030 report](reports/E030_POSITIONAL_INVENTORY_REPORT.md). A successful run ends with `PASS`. A missing, duplicate or mismatched row fails the run. Only the strict native counts are checked. The spacing variants, alternate sign units and later validation studies are outside this check.

The [public atlas example](count_labels.py) builds an in-memory SQLite table from all five public readings and uses the [original selection logic](src/corpus/campaign_atlas.py). It counts one location even when multiple editors transcribed it. Expect 254 zodiac and 119 pharmaceutical locations on a corpus of 169 panels. The [historical census](reports/E2360_FIRST_CENSUS.md) used a larger inventory of 171 panels and found 254 and 178 respectively. Cite the population you used. No pictures or label meanings are scored.

`reproduce.py` works from aggregate tables. For another analysis, read one JSON object per line from a single file in [corpus](corpus). Filter by split, source and eligibility before counting. The [parser](src/corpus/ivtff.py) documents normalization. Keep doubtful readings separate and preserve the record identifiers.

## Reuse individual methods

These selected tests use synthetic examples and the Python 3.13 standard library. Passing them checks the implementation on those examples. It does not reproduce a historical model fit.

```sh
python -m unittest discover -s tests -p test_qy_compression.py
python -m unittest discover -s tests -p test_campaign_atlas.py
python -m unittest discover -s tests -p test_campaign_scoring.py
python -m unittest discover -s tests -p test_campaign_slots.py
python -m unittest discover -s tests -p test_campaign_rivals.py
python -m unittest discover -s tests -p test_campaign_native.py
```

For a model with no file access, see [whole-word prediction](tools/sheet_pair_model.py). For a worked probability check, compare the [q/y model](src/statistics/qy_compression.py) with [its tests](tests/test_qy_compression.py). For a comparison that should sometimes reject every offered answer, see [scoring](src/statistics/campaign_scoring.py). A separate [E1286 example](tests/test_E1286.py) was tested with NumPy 2.3.2.

### Known gaps in historical tests

The archived order and panel tests require external conversion and generator files. The tally and zodiac tests reference omitted modules. Calibration and prediction tests also depend on an unavailable E1338 module, even with NumPy installed. These are known examples from a targeted check. There is no verified environment for running the entire historical collection. Do not interpret an unavailable input as a failed scientific prediction.

## Corpus provenance and terms

The five source files are provided under [CC0](https://www.voynich.nu/roadmap.html) by the [transcription maintainer](https://voynich.nu/transcr.html). The original transcriptions remain CC0. [Source manifest](corpus/sources.json) gives URLs, retrieval dates and original file hashes. The distributed JSON Lines files are selected parsed records, so their file hashes differ from the originals. See [checksums](SHA256SUMS) for this edition.

| Code | Reading |
| --- | --- |
| ZL | René Zandbergen's part of the Landini and Zandbergen transcription |
| IT | Takeshi Takahashi via the Landini and Stolfi interlinear |
| CD | Currier and D'Imperio |
| FG | First Study Group via Reeds, Guy and the interlinear |
| GC | Glen Claston's voyn101 |

The development inventory contains 47 training and 27 validation groups. Both are previously exposed. Coverage varies by reading. A manuscript location can appear in several readings. In each record, `raw_text` preserves notation, `flags` and `boundaries` retain ambiguity, and `strict_tokens` can be null. The field `line_analysis_eligible` is specific to the strict line analysis. Do not silently convert ineligible locations into empty lines.

## Reading historical studies

- Start with the decision report and check its population, exclusions and comparison rule against the original plan. Reports sometimes refer to earlier findings that later studies superseded.
- Source files are preserved as separate modules. Some historical tools execute immediately, create files, access the network or require archive-specific paths and dependencies. Read a chosen entry point before running it in a disposable checkout. Avoid launching the entire tools directory or all historical tests as a batch.
- The archive includes selected machine-readable results. It omits reserved manuscript material, private records, third-party downloads, unverified media, environments, caches and many intermediate artifacts. Some programs depend on omitted files, external packages or original Git history. A linked source file does not establish a complete reproduction.
- Some historical documents have lines removed for privacy or access restrictions. Plain text in place of a local link indicates an unavailable artifact. Historical hashes and revision identifiers describe the original archive. They can differ from this edition.
- [BSD 3-Clause](LICENSE) covers original software. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) covers original research prose and original database contributions where rights apply. Citations and third-party excerpts remain subject to their own terms. See [citation metadata](CITATION.cff).

## Source corrections

Four files had missing spaces in the archived source. This edition separates `or 443` in `src/corpus/wattenbach_literal_routes.py`, `__file__ for` in `tools/freeze_E902.py` and `tools/freeze_E946.py`, and `else 2` in `tools/qualify_E1045.py`. These are syntax repairs only. No scientific outcome was recomputed with those files.
