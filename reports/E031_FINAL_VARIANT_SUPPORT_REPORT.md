_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E031: enough comparable r/m forms for a bounded prediction test

Completed 2026-09-20. [Frozen protocol](../experiments/E031_context_support_protocol_v1.md), [preregistration](../data/metadata/E031_preregistration.json). H009 readiness audit only. No model was fitted, effect estimated, letter merged, sound assigned, or language identified. Main validation/test text remains unused computationally.

## Plain-language explanation

The next test is feasible, but the useful sample is small. We looked for forms that are identical except for the last symbol, r or m, and checked whether both endings occur in comparable line positions on the same folio. A folio groups the related manuscript surfaces already defined by the project.

The two transcriptions provide **118 and 126 occurrences** in groups that allow this comparison, spread across **13 physical folios** in each transcription. This passes the minimum requirements we chose before seeing the answer. Restricting the comparison to cases where the alternate transcription system treats r and m as separate final units still passes.

However, only about **15–16%** of the original strict comparison candidates remain after matching both the preceding text and folio. Most small groups do not contain every combination. One folio supplies about 40% of the usable occurrences. When we also require the same paragraph-marker status, one transcription falls below our preset minimum. We preserved that failure.

This is progress in designing a fair test, not evidence that r and m necessarily mean or sound the same. The next experiment should ask whether line position improves prediction of the original spelling on excluded training folios. It must preserve the original letters and count its mistakes. We have not translated anything or strengthened the Hebrew/juniper claims directly.

## Question, sample and terminology

E030 established a strong r/m line-position contrast in selected training prose. A possible alternative explanation is that different words occur in different positions. E031 asks how much support remains when we match their literal preceding text, called a **surface base**. This term makes no morphological or semantic claim.

We reused all 16 E030 view/cohort memberships: native, witness-matched and split/join-matched subsets. Candidate tokens end in literal EVA r or m. Empty bases and first-token positions are preserved in the ledger but excluded from the interior-versus-last comparison. E030's exclusions, including short lines and uncertain/linked/interrupted loci, remain unchanged. Word boundaries and line proxies are transcription-dependent.

The primary source comparison uses **679 strict eligible loci shared by ZL and IT**. It contains 782 ZL and 784 IT comparison candidates before the unit-compatibility filter. Different token readings/segmentation mean matching loci does not force identical token counts. The witnesses overlap physically and are not independent replications.

For each occupied matching group we save all four cells: interior-r, interior-m, last-r and last-m, including zeros. A group permits variation when both positions and both endings occur, so more than one table can have its observed margins. This does not require all four observed cells to be populated: a group with only interior-r and last-m can still be variable. We report these two notions separately and attach no p-value or causal meaning to either.

## Primary readiness result

The primary rule required BASE_FOLIO support to pass in **both strict matched witnesses**. A canonical-unit follow-up additionally required the compatible-STA panel to pass in both. All four gates pass:

| Witness / panel | Candidates in panel | Occurrences in variable groups | Bases | Folios | Groups / all four cells positive | Gate |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| ZL / ALL_EVA | 782 | 118 | 16 | 13 | 27 / 2 | Pass |
| ZL / STA_STANDALONE | 722 | 116 | 15 | 13 | 26 / 2 | Pass |
| IT / ALL_EVA | 784 | 126 | 19 | 13 | 30 / 1 | Pass |
| IT / STA_STANDALONE | 727 | 122 | 17 | 13 | 28 / 1 | Pass |

The practical floors were 100 occurrences in variable groups; five bases; ten physical folios; 20 of each ending and each line position; three development folds with both endings and positions; and no base or folio exceeding half the retained occurrences. These are feasibility conventions, not power calculations. Every component is saved, including low-support and failed configurations.

All four primary configurations represent all five development folds, but the folds are uneven and previously reused. In primary ALL_EVA, the largest base contributes 23.73% ZL / 22.22% IT, and the largest folio contributes **39.83% / 40.48%**. The corresponding standalone-unit folio concentrations are 40.52% / 40.16%. Passing the 50% cap does not remove that concentration or make occurrences independent.

The retained primary cells are:

| Witness, primary ALL_EVA | Interior-r | Interior-m | Last-r | Last-m |
| --- | ---: | ---: | ---: | ---: |
| ZL | 76 | 8 | 7 | 27 |
| IT | 82 | 7 | 6 | 31 |

These counts describe the support selected using observed endings and positions. They are **not** a conditional effect estimate and must not select a later evaluation sample based on its outcomes. Only two ZL groups and one IT group have all four observed cells positive. A later fit must handle sparse data and backoff explicitly.

## How much matching removes

| Matching scope, all EVA | ZL retained occurrences | IT retained occurrences | Readiness |
| --- | ---: | ---: | --- |
| BASE | 407 | 426 | ZL pass; IT pass |
| BASE_PARAGRAPH | 341 | 357 | ZL pass; IT pass |
| BASE_FOLIO | 118 | 126 | ZL pass; IT pass |
| BASE_FOLIO_PARAGRAPH | 96 | 104 | ZL fail; IT pass |

Matching only the base preserves about half the candidates. Matching base and folio leaves **118/782 (15.09%)** ZL and **126/784 (16.07%)** IT. The additional paragraph-marker condition leaves 96 ZL and 104 IT occurrences. **ZL fails the frozen 100-occurrence floor**; its standalone-unit version also retains 96 and fails. We do not reinterpret four missing occurrences as permission to lower the threshold. IT retains 102 after the standalone filter and passes that sensitivity.

The paragraph categories are explicitly marked end versus **unmarked/unknown**. They are not verified paragraph-final/interior classes. The sensitivity changes the matching question; it does not establish that paragraph effects are absent or that a true paragraph-conditioned comparison is ready.


All 128 registered configurations are preserved. Four fail a readiness gate, all at BASE_FOLIO_PARAGRAPH in ZL strict native or strict matched material, across the two panels. The other 124 are overlapping sensitivity configurations, often identical; their pass count is not a measure of scientific confidence.

## Representation and spacing checks

For each observed source/base combination, we constructed base+r and base+m **as hypothetical spellings**, verified exact conversion and round trip, and checked whether only a standalone terminal unit changes. We did not claim both hypothetical forms occur in the manuscript. There are 1,202 distinct source/base checks across the full candidate inventory: 570 ZL and 632 IT. Of these, 488 and 538 respectively meet standalone compatibility. These include candidates excluded from the primary interior/last comparison and are not the primary sample denominator.

Failures of standalone compatibility involve canonical r-side endings ir, iir or iiir while the m side ends in standalone m. Replacing one EVA codepoint therefore need not replace one canonical unit. All such bases remain in ALL_EVA and are explicitly excluded only from the predeclared STA_STANDALONE panel. This does not settle the correct historical glyph units.

In the strict matched primary sample, the compatibility filter reduces the candidate pools from 782 to 722 and from 784 to 727, but reduces within-folio variable support only from 118 to 116 and 126 to 122. Both panels pass, yet should remain separate in future modeling.

The same-locus ZL spacing comparison also passes at BASE_FOLIO:

| ZL matched spacing / panel | Candidates | Variable-group occurrences | Bases | Folios | Gate |
| --- | ---: | ---: | ---: | ---: | --- |
| uncertain-split-v1 / ALL_EVA | 1589 | 380 | 31 | 18 | Pass |
| uncertain-split-v1 / STA_STANDALONE | 1447 | 374 | 29 | 18 | Pass |
| uncertain-join-v1 / ALL_EVA | 1444 | 285 | 31 | 17 | Pass |
| uncertain-join-v1 / STA_STANDALONE | 1321 | 278 | 28 | 17 | Pass |

Split/join changes the actual surface bases and comparable support even on the same 1,211 loci. It is a sensitivity analysis, not additional independent material. IT's policies remain redundant under these source conventions.

## Decision and next design

Proceed to designing a **small normalized original-string prediction test**, outlined in [E032](../experiments/E032_design_brief.md). That brief proposes preserving the baseline probability mass assigned to r and m and learning how to divide it between their original spellings. This avoids rewarding a model merely for deleting the distinction.

The next protocol must freeze models, smoothing, controls and evaluation membership before fitting. Fit only on fitting-fold observations; include eligible evaluation strings regardless of whether they formed a variable E031 group. Compare base-conditioned prediction with line-conditioned prediction and appropriately matched alternatives, and preserve unseen-base cases, negative folds and all exceptions. The existing development folds are adaptive research material, not fresh confirmation.

E031 does not establish allography, morphology, common sound, common meaning, Hebrew, or a botanical reading. A shared written base can have multiple explanations. Independent source/image evidence remains necessary for stronger interpretation. Novelty is unestablished; the candidate pair was externally suggested before E030. E029 remains a preserved alternative mechanism question.

## Verification and preservation

The numerical run took **5.48 seconds**, independent verification **4.71 seconds**. All **18 relevant scientific tests** pass, including exhaustive small fixed-margin support checks and synthetic cases separating cross-folio from within-folio evidence. Independent code reconstructs **11,847 candidate occurrences**, **1,202 source/base transformations**, **12,586 conversion spans**, **87,795 context tables** and all **128 readiness summaries**. Counts overlap across views/configurations; they are audit sizes, not independent sample sizes. Every prior sealed report/source check passed.

No failed numerical run, protocol deviation, model fitting, new source acquisition, image classification, main-holdout computation, GPU/cloud job or package installation occurred. Core artifacts are about 3.77 MB before report/figure/validation. The figure was visually inspected. No long-running job remains.

- [Full results, all gates and provenance](../results/E031/v1/results.json)
- All candidate tokens and exclusions
- Hypothetical transformation ledger
- All context tables and membership, cohort candidate membership
- [Independent verification](../results/E031/v1/validation.json), test log

For a fresh reproduction, use `python tools/run_final_variant_support.py --output results/E031/reproduction-1`. Existing output directories are refused. `python tools/verify_final_variant_support.py` verifies canonical v1 and preserves its initial validation/test files on repeats. All earlier experiments, LR001 and original design briefs remain unchanged.
