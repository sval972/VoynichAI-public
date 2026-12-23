# E037 — Line-final excess persists within the same base and physical folio

2026-09-21. Exact descriptive reference calculation. The registered direction criterion passes. This is adaptive calibration of a restricted reassignment model, not independent confirmation, decipherment or a language identification.

## Plain-language explanation

Perhaps m appears at line ends simply because different pages or different word forms have different letter frequencies. We checked a narrower comparison: keep the same preceding letters and the same physical folio together, preserve how many r and m endings occur there, and preserve how many words occupy line-end positions. Then calculate what random reassignment of those endings would produce.

There are about **15 more line-final m cases in ZL and 18 more in IT** than that restricted model expects. Removing any one physical folio leaves the excess positive. So this particular page-and-word-composition explanation does not recreate the observed pattern well.

The useful comparisons are still small: **118 and 126 occurrences across 13 physical folios**, and a large foldout supplies about 40% of that usable sample. The calculation assumes endings could be reassigned freely within these groups. Actual writing can contain syntax, repeated phrases, local dependencies and scribal rules that violate that assumption. Therefore even a very small reference tail does not prove a linguistic mechanism or tell us what r and m mean.

This is a good point to stop refining the same statistical pattern and seek different evidence. The next proposed task checks whether a historical manuscript with known final letter forms, such as Hebrew forms, can provide a fair control with original line endings preserved. It is a source-readiness task, not a claim that Voynich is Hebrew.

## Scope, prior knowledge and exact reference

[Protocol](../experiments/E037_conditional_protocol_v1.md) and [registration](../data/metadata/E037_preregistration.json) precede these excess/tail calculations, but E031 contingency tables and earlier position effects had already been inspected. The candidate pair and matching choices are adaptive research choices. No tail should be reported as a new discovery p-value.

Use the four E032 cohorts, both EVA/standalone masks and two matching scopes, for sixteen overlapping configurations. BASE_FOLIO matches literal preceding text and physical folio. BASE_FOLIO_PARAGRAPH additionally matches marked paragraph end versus unmarked/unknown. The original support gates are retained; low-support sensitivities are not promoted by small tail values. There is no new predictor, smoothing choice, transcript correction, new image or main-holdout computation.

For a stratum with n tokens, l last-position slots and m m-endings, uniformly reassigning those m labels gives weight choose(l,x) × choose(n-l,m-x) for x last-m cases, divided by choose(n,m). Independently combining these stratum distributions defines the restricted reference. Integer convolution preserves the entire exact distribution; expected last-m count is the sum of l×m/n. The reported upper tail is reference mass at least as high as observed. It is neither the probability that the manuscript is random nor the probability that allography is true.

Every occupied stratum is included. A deterministic stratum cannot change its count under the reference: it adds equally to observed and expected totals, and contributes zero excess. Conditioning on margins also fixes which strata are variable; we do not claim the variable subset is an unbiased sample of manuscript writing.

## Primary comparison

| Quantity, ALL_EVA / BASE_FOLIO | ZL | IT |
|---|---:|---:|
| All eligible r/m occurrences | 782 | 784 |
| Variable occurrences | 118 | 126 |
| Variable strata | 27 | 30 |
| Variable physical folios | 13 | 13 |
| Observed last-m, all strata | 100 | 106 |
| Expected last-m, all strata | 85.059307 | 88.451476 |
| Observed last-m, variable strata | 27 | 31 |
| Expected last-m, variable strata | 12.059307 | 13.451476 |
| Excess observed minus expected | 14.940693 | 17.548524 |
| Upper-tail reference mass | 2.92929e-09 | 2.64097e-11 |
| Smallest excess after any one folio removal | 10.520996 | 11.842424 |

The descriptive direction criterion passes: positive excess in both witnesses, and positive excess after every single-folio removal. ZL's total 100 observed last-m includes 73 deterministic cases; IT's 106 includes 75. Those fixed cases are not additional evidence of the association. The changeable groups contain 27 versus roughly 12.06 expected in ZL, and 31 versus 13.45 in IT.

The small upper-tail masses measure a poor match to the specified independent reassignment reference. They do not remove model-assumption problems, adaptive selection or repeated use of development material. No corrected hypothesis-discovery significance level is claimed. The two witnesses are readings of overlapping physical material, not independent manuscripts.

## Concentration and complete deletion sensitivity

ZL: f85_f86 contributes 4.419697 excess cases (29.6% of the total excess) and 47 of 118 variable occurrences (39.8%). Across every single-folio deletion, remaining excess ranges from 10.520996 to 14.940693. All folio-specific distributions, including deterministic-only folios, are retained.

IT: f85_f86 contributes 5.706099 excess cases (32.5% of the total excess) and 51 of 126 variable occurrences (40.5%). Across every single-folio deletion, remaining excess ranges from 11.842424 to 17.548524. All folio-specific distributions, including deterministic-only folios, are retained.

Removing the largest contributor still leaves the direction positive, but this is a descriptive concentration check, not a confidence interval or leave-one-folio-out prediction experiment. It does not make the remaining occurrences independent.

## All unit, spacing and paragraph sensitivities

| Cohort / mask / matching scope | Variable occurrences | Excess | Upper-tail reference mass | Smallest deletion excess | Original readiness |
|---|---:|---:|---:|---:|---|
| ZL / strict-v1 / witness_matched / ALL_EVA / BASE_FOLIO | 118 | 14.940693 | 2.92929e-09 | 10.520996 | Pass |
| ZL / strict-v1 / witness_matched / ALL_EVA / BASE_FOLIO_PARAGRAPH | 96 | 12.291270 | 3.79311e-07 | 9.073810 | **Fail** |
| ZL / strict-v1 / witness_matched / STA_STANDALONE / BASE_FOLIO | 116 | 14.440693 | 5.53095e-09 | 10.020996 | Pass |
| ZL / strict-v1 / witness_matched / STA_STANDALONE / BASE_FOLIO_PARAGRAPH | 96 | 12.291270 | 3.79311e-07 | 9.073810 | **Fail** |
| IT / strict-v1 / witness_matched / ALL_EVA / BASE_FOLIO | 126 | 17.548524 | 2.64097e-11 | 11.842424 | Pass |
| IT / strict-v1 / witness_matched / ALL_EVA / BASE_FOLIO_PARAGRAPH | 104 | 14.794444 | 5.41344e-09 | 10.308333 | Pass |
| IT / strict-v1 / witness_matched / STA_STANDALONE / BASE_FOLIO | 122 | 16.548524 | 9.74405e-11 | 11.342424 | Pass |
| IT / strict-v1 / witness_matched / STA_STANDALONE / BASE_FOLIO_PARAGRAPH | 102 | 14.294444 | 1.0245e-08 | 10.308333 | Pass |
| ZL / uncertain-split-v1 / spacing_matched / ALL_EVA / BASE_FOLIO | 380 | 49.569232 | 3.14774e-35 | 38.049083 | Pass |
| ZL / uncertain-split-v1 / spacing_matched / ALL_EVA / BASE_FOLIO_PARAGRAPH | 340 | 45.753759 | 2.89e-31 | 35.414286 | Pass |
| ZL / uncertain-split-v1 / spacing_matched / STA_STANDALONE / BASE_FOLIO | 374 | 48.069232 | 3.40271e-34 | 37.549083 | Pass |
| ZL / uncertain-split-v1 / spacing_matched / STA_STANDALONE / BASE_FOLIO_PARAGRAPH | 336 | 44.753759 | 1.5704e-30 | 35.414286 | Pass |
| ZL / uncertain-join-v1 / spacing_matched / ALL_EVA / BASE_FOLIO | 285 | 40.010693 | 4.43552e-27 | 28.588095 | Pass |
| ZL / uncertain-join-v1 / spacing_matched / ALL_EVA / BASE_FOLIO_PARAGRAPH | 256 | 36.302353 | 1.32389e-23 | 26.121429 | Pass |
| ZL / uncertain-join-v1 / spacing_matched / STA_STANDALONE / BASE_FOLIO | 278 | 38.344026 | 4.81309e-26 | 28.088095 | Pass |
| ZL / uncertain-join-v1 / spacing_matched / STA_STANDALONE / BASE_FOLIO_PARAGRAPH | 251 | 35.135686 | 7.24463e-23 | 26.121429 | Pass |

Every displayed excess and every deletion excess is positive. However, both strict ZL paragraph-matched masks retain only 96 variable occurrences and **still fail** E031's 100-occurrence readiness floor. Their small reference tails do not override this failure. Paragraph markers are incomplete, and the categories are marked versus unknown, not known final versus nonfinal paragraphs. The sixteen rows overlap substantially and must not be counted as sixteen independent confirmations.

Spacing changes the bases and comparison support; larger split/join samples are not a neutral increase in precision for the strict question. The standalone mask reduces some ambiguous unit replacements but does not establish a historically correct alphabet.

## What this changes, and what it does not

Under the restricted exchangeable assignment reference, fixing exact bases and physical folios is insufficient to recreate the observed line-final m statistic. Together with E036's across-folio prediction, this makes a solely marginal page/word-frequency explanation less adequate. The evidence remains compatible with several context-dependent writing mechanisms, including distinct endings or abbreviations as well as possible positional variants.

No result here identifies common sounds, common meanings, a botanical name, Hebrew or another language. Genuine syntax and other unmeasured dependencies can produce nonexchangeable endings. Main holdouts remain reserved; no new evidence was obtained from previously unseen manuscript material. Historical novelty is not claimed.

[E038 design](../experiments/E038_design_brief.md) switches to historical terminal-form control readiness. Original manuscript line breaks, forms, uncertainty and provenance must be available before fitting any comparator. Standard Hebrew word-final forms alone do not predict an extra line-final preference among already word-final signs. Preserve that distinction, source failures and the separation between H009 mechanism, H010 botanical anchors and H011 Hebrew encoding. Stop extending this predictor/conditioning family without new independent evidence; E029 remains preserved/deferred.

## Verification and preservation

Seven scientific tests pass, including exhaustive assignment checks for all small margins up to seven slots, joint enumeration, deterministic/empty distributions, invalid margins, label symmetry and folio deletion. Native calculation took 14.30s; independent verification took 69.23s. The verifier rebuilt 11,800 contingency tables from E030 source records and independent compatible-unit conversion, matched E031 tables, then checked 13,200 full/stratum/folio/deletion distributions through sequential slot-assignment recurrence and exact rational convolution. All 684 prior unique hashes pass. No failed run, changed protocol, package installation, GPU/Azure, new images or main-holdout computation. No active job remains.

Evidence: complete results and exact rational distributions, [independent validation](../results/E037/v1/validation.json), tests, artifact seal. Read-only verification: `python tools/verify_conditional_layout.py`. All earlier artifacts remain unchanged.
