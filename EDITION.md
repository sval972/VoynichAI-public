# Working with the research archive

The [study index](STUDIES.md) links individual studies to available reports, protocols, programs, tests and numerical results. Numbers are historical identifiers. A high number does not imply a successful or independent experiment.

## Run an analysis on manuscript records

Use Python 3.13 from the root. No installation or network access is needed for these commands.

```sh
python replicate.py
python reproduce.py
python -m unittest test_reproduce
python -m unittest discover -s tests -p test_positional_inventory.py
python -m unittest discover -s tests -p test_character_entropy.py
```

The first command reads the actual IT and ZL records and calls the original [positional inventory](src/statistics/positional_inventory.py). It should find 14,251 tokens on 1,575 IT lines and 5,682 tokens on 682 ZL lines. It checks the four published m and n counts and displays r for comparison. This reruns the strict native part of E030. The spacing variants, alternate sign units and later validation studies are separate experiments.

The second command works from aggregate tables. For another analysis, read one JSON object per line from a single file in [corpus](corpus). Filter by split, source and eligibility before counting. The [parser](src/corpus/ivtff.py) documents normalization. Keep doubtful readings separate and preserve the record identifiers.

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
