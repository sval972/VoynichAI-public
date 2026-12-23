_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E019: broad historical coverage, with a failed translation-readiness gate

Completed 2026-09-19. [Frozen protocol](../experiments/E019_casebooks_protocol_v1.md); selection; results; [independent verification](../results/E019/v1/validation.json).

## Plain-language explanation

We selected 256 historical case records without reading their contents first. The selection came from a fixed public-repository snapshot, using a reproducible rule based only on filenames. All 256 files downloaded correctly and could be parsed.

The sample has useful breadth: 219 provisional physical folios across 54 manuscript identifiers. But one of our checks failed. We had required translation links to connect whole text divisions. Nineteen links actually connect short phrases inside paragraphs. If we used the original rule to extract text now, English translations could remain mixed into the original writing.

This is a useful failure. It tells us exactly what to fix before making a Voynich comparison. It is **not evidence that the historical edition is defective**, and we did not discard the troublesome records or loosen the check after seeing them. The next study must explicitly handle phrase-level translations while preserving the originals, uncertainties and editorial choices.

A separate XML parser reproduced every inventory and the failed check. All 164 scientific tests pass. We have not trained a new model, computed a historical prediction score, or translated Voynich in this round.

## Fixed sample and source preservation

The frame is the 79,881-case tree at Casebooks repository commit `9d42295d72b5ba8889575a32d79311cc72bce73a`. The already inspected CASE1/CASE2 are excluded. SHA-256 ranking of a fixed prefix plus filename selects 256 of the remaining 79,879 records. The complete selection was saved before corpus requests. No failed, damaged or linguistically inconvenient case was replaced. Case IDs are not treated as chronological positions.

Unique raw text totals **1,307,149 bytes**, preserved in the ignored project-local cache. All file sizes and Git blob hashes match the pinned tree. The canonical v2 manifest has one row per selected record. Acquisition used 257 requests, including one retry, and 1,307,696 downloaded bytes, within the frozen caps. Every successful source is a checkpoint; the download and inventory are complete, with no background job.

One transient manifest-write failure occurred after a source file had already been saved and appended in memory. The retry downloaded identical bytes but duplicated CASE14404 in the in-memory manifest. Before inventory, we verified all 256 unique source hashes, saved the original script/manifest/ledger under `results/E019/failed_acquisition_v1/`, and wrote the deduplicated v2 manifest. Repair evidence preserves both attempts. No source bytes changed and no duplicate contributed to the analysis. The old acquisition script is retained as evidence and should not be used as a new downloader without a separately tested repair.

## Prospective support gates

| Gate | Frozen requirement | Observed | Result |
|---|---|---|---|
| G1 acquisition | At least 240 exact files independently parsed | 256/256 | Pass |
| G2 source groups | At least 30 provisional physical folios from at least 3 manuscript identifiers | 219 folios / 54 identifiers | Pass |
| G3 editorial links | Every translation link connects two distinct local division IDs, with no role contradiction | 5 division pairs accepted; 19 phrase pairs fail the division requirement | **Fail** |


The 19 failed links occur in 17 files. Independent diagnosis finds all 19 connect `foreign` to `seg` elements; the other five connect `div` to `div`. Thus the present failure is a too-narrow element-type assumption. The diagnosis does not retroactively pass G3 or produce translation-clean text. No predictive benchmark follows from E019 under the frozen rule.

Location rules accept 224 records. Thirty-one have a label outside the frozen four-digit-folio-side syntax and one has a missing or multi-side locus. These exclusions are retained even if a future protocol can interpret some of them safely. The accepted keys drop r/v to keep both sides of a physical folio together. Their 54 manuscript identifiers are repository locations, not 54 independent writing traditions; nearby pages, volumes, repeated patients and scribes can remain related.

## What the markup actually contains

All original XML branches and uncertainty remain preserved. The inventory counts structure and hashes text; it does not concatenate alternatives into a usable transcription.

| Choice branch family | Occurrences |
|---|---:|
| orig / reg | 501 |
| orig / reg with gloss type | 238 |
| orig / reg / additional gloss | 39 |
| sic / corr | 49 |
| sic / corr with delText type | 6 |
| sic / corr with noText type | 15 |
| **All choices** | **848** |

Fourteen choices contain a glyph element outside divisions currently classified as translations. This is a structural count, **not an abbreviation count**: abbreviations may be encoded by ordinary characters, combining marks or formatting, and glyphs may have other functions. All inventoried glyph references resolve locally. No source or body U+FFFD replacement characters were found.

| Editorial intervention | Occurrences outside currently tagged translation divisions | Records containing it |
|---|---:|---:|
| Addition | 103 | 73 |
| Deletion | 90 | 67 |
| Substitution container | 54 | 45 |
| Gap | 12 | 12 |
| Supplied text | 22 | 20 |
| Unclear text | 18 | 17 |
| Editorial note | 6 | 6 |

Those counts use the frozen division-based translation classification, which failed the broader link gate. They must not be described as fully translation-clean original-text counts. Nested interventions and choices mean categories can overlap. Their presence warns against treating every body text node as a historical word.

Metadata marks English in all 256 records, Latin in 22 and Greek in one; categories overlap and describe metadata coverage, not a freshly identified underlying language. Hand metadata occurrences are Richard Napier 193, Simon Forman 36, Gerence James 16, Ralph Ruddle 7 and Richard Napier the nephew 4. Multiple hands can occur in one record. Sampling declarations distinguish 239 question-section records and 17 whole-entry records; neither implies complete continuous manuscript coverage.

The [first-party repository](https://github.com/CasebooksProject/casebooks-data) and the [E018 provenance audit](E018_SOURCE_PROVENANCE_REPORT.md) document the source route. Its pinned data license is CC BY-NC-SA 4.0, separate from images. Later period, genre, selected questions and editorial conventions remain comparison limits. No source-level difference from Voynich is estimated here.

## Independent checks and operations

ElementTree independently parses all 256 sources with only the pinned, checked entity declarations embedded locally; there is no network entity resolution. It reconstructs element/attribute counts, IDs, comments, choice branches, glyph links, translation classification, interventions, metadata and provisional folio keys. It also independently reselects every filename, recomputes source Git/SHA-256 hashes, checks the acquisition repair and rederives every gate and summary. All 164 scientific tests and every earlier frozen seal pass.

The structure inventory took 1.17 seconds after prior preservation checks; the download took a few minutes. No GPU, Azure, new package or main Voynich validation/test text was used. The failed support gate is a research outcome, distinct from software verification passing.

Repeat the saved audit with `python tools/verify_casebooks_inventory.py`; it preserves the original validation log. Raw records, all source paths and both accepted and unsupported location metadata remain available for a newly frozen extraction design. Earlier manifests/results/protocols stay unchanged.

## Next decision

Freeze a new protocol that handles both whole-division and phrase-level original/translation links and audits every resolved role. Only after that should paired original/regularized readings and conservative source-contiguous windows be extracted. Preserve alternate readings, damaged spans, insertions/deletions, glyph identities, source group ambiguity and separate gloss alternatives. Regularization remains a mixture of editorial changes, not a pure abbreviation intervention. Keep the E011/E017 models fixed, preserve E019's failed gate, and avoid a new experiment near account exhaustion unless its full verification/report checkpoint can be finished.
