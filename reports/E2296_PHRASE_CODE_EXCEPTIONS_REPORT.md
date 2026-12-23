# Stable word substitution preserves more phrase repetitions than the matched manuscript in the sampled texts

## Plain-language account

A scribe who always assigns each different word its own fixed code preserves every repeated phrase, even if the code words look nothing like the originals. We placed disjoint stretches of two historical texts into the observed manuscript line lengths and counted repeated three-word phrases between physical groups. We then asked how many *individual occurrences* would have to break the dictionary rule before there were as few repeated phrases as in the manuscript sample.

Every Latin sample in all three layouts required changes to **more than 0.5% of its retained words**. For example, on the IT layout the lower bounds ranged from 39 to 88 of 4,216 words. Concrete constructions reaching the manuscript count changed between 40 and 115. The number needed for a particular sample lies between its two bounds. The constructions used a new spelling at every edited position and could inspect the entire passage.

All seven Gothic samples per layout had more phrase repeats than the manuscript. Five of seven per layout required more than 0.5% exceptions. Seven falls below the registered eight-sample threshold, so the formal Gothic comparison is insufficient. These are specific passages of edited texts. Other authors, topics, token divisions or writing systems may behave differently.

## Results by matched layout

| Layout | Retained words / native matching pairs | Latin original pairs, range | Latin necessary changes, range (median) | Latin sufficient changes, range (median) | Gothic necessary / sufficient changes, ranges |
|---|---:|---:|---:|---:|---:|
| FSG | 4,236 / 3 | 63–799 | 29–79 (47.5) | 33–104 (51) | 11–86 / 13–98 |
| IT | 4,216 / 0 | 62–744 | 39–88 (53) | 40–115 (59) | 12–86 / 13–105 |
| ZL | 4,168 / 0 | 61–718 | 30–87 (50) | 34–114 (58) | 10–87 / 10–98 |

Each layout uses the same 501 manuscript loci and preserves its own word divisions. Each historical sample occupies a different contiguous stretch within a given layout; results across layouts share the same historical sources. We discarded the first eligible word at every imposed line and barred triples crossing an original sentence or excluded token. A match needs three different words in the same order on different physical groups. No spelling, lemma or translation from the Voynich manuscript was supplied.

A single change can disrupt many phrase matches, so the raw difference in matching-pair counts overstates the necessary number of changes. The lower bounds account for those overlaps. The upper bounds directly verify a consistent recoded text. They address phrase repetition alone. Neither a one-use spelling nor a fixed substitution supplies a coherent historical reading.

## Cycle 38 decision and verification

E2294 excludes near-verbatim whole-line repetition on the shared long-line roster. E2295 finds sparse shorter recurrence without a shared excess over preserved word pairs. E2296 shows that the near absence is consequential for literal word-dictionary encodings of these known Latin samples. These conclusions establish internal mechanism constraints; no historical plaintext or language is established.

Next compare the unrestricted one-use exceptions with a finite, reusable code. A rotating set of word dictionaries can break a repeated phrase only when its starting phase differs. Certify how many phases are unavoidable even if each line may start anywhere, construct coherent assignments, and measure whether a fixed rotation retains the manuscript's amount of single-word and adjacent-pair reuse at the same time. This tests a specific tradeoff missed by the unrestricted construction.

The [registered experiment](../experiments/E2296_PHRASE_CODE_EXCEPTIONS.md) was frozen at `bfb09fbecc5da4609fda492dbcc8d89f3eab5f43`. The auditor applied injective numerical labels and the constructive exceptions, recounted complete resulting texts, and verified the disjoint certificates. Summary SHA256 `4ce49b44101e0e87fcb6af84a0ffe814eb25faf2f4a9b06e43ccf19b079973ac`. All twelve manuscript or historical admissions closed. No protected evaluation data were used.
