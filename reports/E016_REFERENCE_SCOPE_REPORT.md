_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E016: reference scope changes the historical sign, but not this source contrast

Completed 2026-09-19. [Frozen protocol](../experiments/E016_reference_protocol_v1.md); results; [independent verification](../results/E016/v1/validation.json).

## Plain-language explanation

We kept exactly the same sampled words and real neighboring pairs from the previous experiment. We changed only the comparison rule: how broadly the scrambled reference could move word beginnings. Small-window shuffles preserve very local patterns; broader shuffles preserve less local structure.

This changes the historical score's interpretation. Compared with small-window references, the historical text's raw score is below the scrambled average. Compared with a reference pooled across the sample, it is above that average. The text did not change. The sign belongs to the comparison rule, not to an intrinsic amount of information in the writing.

The **Voynich-minus-historical difference remains positive under all four tested scopes**, at both sample sizes and every fixed unit choice. That makes this particular difference more robust than the historical score's absolute sign. It does not prove that every sensible measure would rank the manuscripts this way, or identify a language or cipher.

All **136 tests** and the independent reconstruction pass, including **307,200 newly generated reference tables**. Next we should ask a more practical question: with the same fitting budget, does a preceding word ending help predict the next beginning on pages excluded from fitting? That will test a specific predictive pattern rather than extend the shuffle analysis indefinitely.

## What changed, and what was fixed

All 16 E015 source/unit configurations, two budgets, 32 samples and source indices remain fixed. There are still 512/1,024 word occurrences and 384/768 real neighboring pairs per sample. Original pair tables and raw MI reproduce E015 exactly in every scope. No new real adjacency is introduced between windows.

The four endpoint references are:

| Scope | Right endpoints may be shuffled within | What stays locally fixed |
|---|---|---|
| WINDOW | Each sampled four-word window | Each three-pair window's marginals; exact E015 references reused |
| SEGMENT | The original native locus or historical conservative run | Source-segment marginals for the selected edges |
| GROUP | Native physical folio or historical page-event occurrence | Source-group marginals for the selected edges |
| POOLED | All selected edges | Whole-sample marginals |

Group membership and encounter order are saved in full. Equal printed historical labels never merge source-event occurrences. New scopes use 100 fixed references each, with the same index draws across paired units/levels. Native folios and historical page occurrences are different grouping units; they are not equated as independent samples. These references shuffle endpoint pairings, whereas E014 reassigned complete words within lexical cells: the two procedures ask different questions.

The measured quantity D is raw plugin MI minus the mean reference MI. D can be negative. It is neither true negative information nor a universally unbiased MI estimator. Larger reference groups do not automatically define the correct historical null.

## Results: means over the 32 fixed samples

All values below are D in bits/boundary. Identical IT policy outputs are displayed once and remain separately preserved.

### 256 windows / 1,024 words

| Source / unit | Window | Source segment | Source group | Pooled |
|---|---:|---:|---:|---:|
| ZL strict / EVA | +0.144014 | +0.148889 | +0.167787 | +0.171012 |
| ZL strict / STA | +0.148343 | +0.151801 | +0.170647 | +0.179646 |
| ZL split / EVA | +0.165407 | +0.169557 | +0.197258 | +0.201433 |
| ZL split / STA | +0.161828 | +0.166154 | +0.195311 | +0.203062 |
| ZL join / EVA | +0.148389 | +0.152766 | +0.178300 | +0.181762 |
| ZL join / STA | +0.144052 | +0.148179 | +0.172772 | +0.181473 |
| IT all policies / EVA | +0.150201 | +0.153833 | +0.182182 | +0.185232 |
| IT all policies / STA | +0.148438 | +0.151985 | +0.180486 | +0.187876 |
| CW abbreviated / codepoints | -0.033405 | -0.032609 | +0.014017 | +0.030634 |
| CW abbreviated / mark groups | -0.063495 | -0.061704 | +0.006178 | +0.030837 |
| CW expanded / codepoints | -0.024603 | -0.024354 | +0.008388 | +0.018701 |
| CW expanded / mark groups | -0.024603 | -0.024354 | +0.008388 | +0.018701 |


### 128 windows / 512 words

| Source / unit | Window | Source segment | Source group | Pooled |
|---|---:|---:|---:|---:|
| ZL strict / EVA | +0.136256 | +0.140407 | +0.166348 | +0.170094 |
| ZL strict / STA | +0.135001 | +0.139280 | +0.161534 | +0.172749 |
| ZL split / EVA | +0.162165 | +0.163615 | +0.191332 | +0.196114 |
| ZL split / STA | +0.155546 | +0.156546 | +0.184701 | +0.194754 |
| ZL join / EVA | +0.135643 | +0.137302 | +0.162824 | +0.166796 |
| ZL join / STA | +0.133242 | +0.134006 | +0.162058 | +0.170537 |
| IT all policies / EVA | +0.140951 | +0.142903 | +0.168157 | +0.173045 |
| IT all policies / STA | +0.129052 | +0.130961 | +0.156089 | +0.165626 |
| CW abbreviated / codepoints | -0.023654 | -0.023802 | +0.001818 | +0.026521 |
| CW abbreviated / mark groups | -0.043064 | -0.042911 | -0.008690 | +0.019854 |
| CW expanded / codepoints | -0.015921 | -0.016522 | +0.002494 | +0.019354 |
| CW expanded / mark groups | -0.015921 | -0.016522 | +0.002494 | +0.019354 |



The historical POOLED means are positive at every fixed level/unit/budget, while WINDOW and SEGMENT means are negative. GROUP is intermediate and includes a negative abbreviated mark-group mean at the smaller budget. This is a controlled reference-scope sensitivity on identical observed text. SEGMENT is often close to WINDOW because many sampled windows come from different original segments; it does not introduce the omitted cross-window observed boundaries.

Raw MI itself is unchanged: for example, at 256 windows strict ZL/EVA remains 0.268405, historical abbreviated codepoints 0.695758 and expanded codepoints 0.487290 on average. The historical raw means are higher, despite the ordering of their reference differences. E016 does not overturn that fact or turn D into an alphabet-independent population measure.

## Cross-source robustness within this reference family

| Scope | Mean native-minus-historical contrast range | Groups positive in every sample |
|---|---:|---:|
| WINDOW | +0.144972 to +0.228902 | 96 / 96 |
| SEGMENT | +0.147483 to +0.231260 | 96 / 96 |
| GROUP | +0.153595 to +0.200022 | 96 / 96 |
| POOLED | +0.139106 to +0.184362 | 96 / 96 |


All **384 comparison groups / 12,288 sample rows** retain positive native-minus-historical D. These are correlated source/unit/budget/scope views, not 384 independent experiments or a significance result. The direction survives the entire registered scope family, but the magnitude changes. No p-values, winning scope, multiple-testing claim, language-family rejection or universal dependence ranking.

The apparent robustness is bounded by the same source limitations as E015: one selected historical edition, conservative and unequal eligibility, distinct alphabet/unit inventories, differing source-group definitions, genre and unknown original glyph/space identity. The E011 native predictors remain fixed; no additional context was fitted here.

## Historical expansion direction is reference-dependent

The following paired means are expanded minus abbreviated D on the same historical word occurrences:

| Windows / unit | Window | Source segment | Source group | Pooled |
|---|---:|---:|---:|---:|
| 128 / C | +0.007734 | +0.007279 | +0.000677 | -0.007167 |
| 128 / M | +0.027144 | +0.026388 | +0.011184 | -0.000500 |
| 256 / C | +0.008801 | +0.008255 | -0.005629 | -0.011934 |
| 256 / M | +0.038892 | +0.037350 | +0.002210 | -0.012137 |


Expansion raises D under WINDOW/SEGMENT at both unit choices and budgets, but lowers the POOLED mean. The small-budget mark-group POOLED change is close to zero (-0.000500), so its sign should not be presented as a strong substantive result. GROUP depends on unit choice and sample budget. Raw expansion differences do not change with scope; only the reference subtraction does. This isolates a cause of the earlier interpretive sensitivity without claiming it explains every difference between E013's full runs and E015's selected samples.

Each new scope uses its own frozen Monte Carlo draws. Therefore a small estimated scope difference includes simulation noise as well as conditioning differences, especially if memberships coincide. At 256 windows, mean per-sample reference-mean Monte Carlo SE is about 0.0011–0.0013 bits for strict ZL/EVA and 0.0024–0.0026 for historical abbreviated codepoints across scopes. These are numerical-precision measures, not historical confidence intervals. Sample percentiles and all individual reference values remain saved.

## Methodological context and limits

Finite-sample information estimation and chance adjustment have established literature; a reference sensitivity alone is not a novelty claim. [Paninski's primary abstract](https://sites.stat.columbia.edu/liam/research/abstracts/info_est-nc-abs.html) discusses bias and misleading error assessment in some estimation regimes. [Vinh, Epps and Bailey (2010)](https://jmlr.org/papers/v11/vinh10a.html) study chance adjustment for clustering comparisons; their normalized measures are not our custom grouped endpoint contrast. The [methodological source note](../literature/notes/E016_reference_methods.md) records the limited review, further primary precedent and a predictive-score identity. No implementation or frozen analysis was changed by this review.

A future held-out log-score gain will also need careful interpretation: it depends on the approximation errors of both predictors and is not automatically true conditional MI. It can nevertheless answer whether a fixed model uses a pattern to improve prediction on excluded source groups. Positive prediction would still not establish semantics, a historical mechanism or a decipherment.

## Verification and preservation

Independent code reconstructs original source windows and unit sequences, encounter-ordered edge groups, every new indexed shuffle, all table hashes and alternate entropy calculations. It verifies **4,096 sample/scope analyses**, **307,200 new reference tables**, exact reuse of **1,024 E015 window analyses**, **12,288 cross-source rows** and **512 expansion rows**. All original raw pair tables are unchanged; the scope difference equals the opposite difference in reference means. IT policy identity, all **136 tests** and all earlier source/code/result/report hashes pass.

Numerical run: **393.49 seconds**, local CPU; about **28.7 MB** with the inspected figure. No failed numerical run or protocol deviation, new corpus download, package, GPU, Azure resource, main-holdout use or external publication. The web literature check is recorded separately and did not alter the computation.

Next: [E017 matched held-out boundary-prediction design](../experiments/E017_design_brief.md). Freeze source-group separation, fitting/evaluation budgets, vocabulary handling, small fixed predictors and synthetic calibration before execution. Stop expanding this reference-scope grid; carry the bounded robustness and its limitations forward.
