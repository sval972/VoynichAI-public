_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# What local boundary prediction can and cannot establish in Voynich transcriptions

Internal methods manuscript, v0.1 — 2026-09-30. Retrospective synthesis of E103–E109. Not submitted, peer reviewed or a decipherment claim. Human authorship and publication contribution remain to be determined.

## Abstract

Local dependencies between apparent Voynich words are longstanding observations. We examine a narrower methodological question: what does finite predictive performance establish once source grouping, conditional references, signed loss accounting, unit representation and restricted predictors are explicit? Two witnesses in two unit representations retain positive local predictive gains in previously exposed training development folds. Printed Latin and English controls have negative raw gains, yet English exceeds its conditional shuffled references. Conserved attribution reveals substantial cancellation. A normalized predictor that changes only the probability of a q-initial event using the previous y-ending event retains a consistent benefit; a matched comparison places most of that benefit at the immediately preceding word. Two fixed original-generator trajectories and a branch-disabled variant do not match this gain. These results constrain specific predictive models and controls. They neither identify a historical mechanism nor establish publication novelty. All displayed numbers link to sealed experiment artifacts.

## Plain-language explanation

**The question:** When one apparent word ends in a particular shape, can that help us guess how the next one begins? If it can, what have we actually learned?

**The approach:** We compared simple prediction rules on different groups of manuscript pages. We also checked real-language books, shuffled comparisons and artificial copying outputs. We kept the prediction task fixed when comparing nearby and more distant words.

**The findings:** A small rule involving shapes transcribed as y and q predicts part of the local pattern. The nearest word is much more helpful than the one before it. The particular copying simulations we tested do not reproduce that advantage. Another useful lesson is that a model can lose against a simple baseline while still outperforming shuffled comparisons: those are different tests.

**The limits:** y and q are transcription labels, not identified sounds. The same pages informed earlier choices, so these are development findings. Earlier researchers already reported the broad pattern. None of this provides a translation or rules out every possible copying process.

**The next step:** Obtain evidence that can distinguish explanations, improve historical controls and design a frozen test whose claims are set before seeing its results. More tuning on the same pages would add less confidence.

## 1. Research position and prior work

Currier's seminar papers described ending-to-next-initial restrictions, especially in Biological B. Reddy and Knight compared cross-validated prediction of initial characters from preceding endings. Smith and Ponzi studied glyph combinations across spaces in different transcriptions and varieties, highlighting y/q and a mismatch for an earlier generated sample. Bowern and Lindemann discuss y before qo and possible grammatical readings. Rozanova and Temerev emphasize local edge information and the difficulty of reproducing it with concrete controls. We claim none of these broad observations as a new discovery [1–5].

Our candidate contribution is a reproducible separation of predictive endpoints, conditional references, loss contributions and restricted-model comparisons. The [E109 audit](../../../reports/E109_BOUNDARY_LITERATURE_REPORT.md) gives page anchors and version qualifications. Timm and Schinner's full article remained unavailable through inspected routes [6]; retained implementation evidence must not be described as complete article replication. The 2026 Python port includes the previous-dy prefix preference, but its calibration and layout template differ from our pinned original-Java trajectories. Their controls are not interchangeable.

## 2. Data and exposure

IT and ZL are distinct transcription witnesses; EVA and STA are distinct unit representations. These four configurations are not four independent manuscripts. Eligible native windows come only from the project's training partition. The physical-group split remains 47 training, 28 validation and 26 test groups; strict eligible subsets differ by witness. Validation and test text were not computationally evaluated here. Public-paper examples and aggregate claims were separately logged as discovery exposure.

Native development uses five source-group folds with 16 deterministic draws per fold. These folds have been reused extensively; feature selection is adaptive. Observations across draws overlap and must not be treated as independent replication. The broader controls use 22 fitting Pliny books and 196 fitting Culpeper entries, preserving their own source groups and explicit normalization. They are edited printed sources, not medieval manuscript controls. English is an expanded nineteenth-century edition. Punctuation removal, apostrophe treatment, ineligible runs and segmentation are inherited unchanged from E087/E103.

## 3. Predictors and endpoints

Let t be the next initial unit and x the preceding terminal unit. Context c contains capped adjacent-word lengths and the boundary's position in a four-word window. U is the smoothed unconditional initial-unit distribution. CTX backs a c-specific distribution toward U with strength 20; EDGE additionally conditions on x and backs toward CTX with the same strength. The fitting vocabulary is fixed from training; unseen evaluation outcomes are represented by UNK. All displayed results include those outcomes (ALL). Previously sealed KNOWN-only sensitivity results preserve the main directions but answer a restricted question.

The loss of an observed outcome is -log2 P(t). A reported X - Y gain means loss(X) minus loss(Y), so positive values favor Y. Finite fitted gain is neither population mutual information nor a translation score. Richer predictors may lose because their conditional cells are sparse.

For the compact QY model let q denote the registered q-initial event and b indicate the registered preceding y-ending event. Fit r=P(q|b,c) with CTX backoff. Then QY(q)=r and, for t other than q, QY(t)=(1-r)CTX(t)/(1-CTX(q)). The probabilities sum to one and preserve the baseline relative probabilities within the non-q outcomes. If q is absent from fitting vocabulary the model falls back to CTX; UNK is never silently substituted for q. YEND instead models all initial outcomes conditional on b. These are fixed event predicates, not phonetic or causal mappings.

For distance comparisons, A uses the immediately previous y-ending event, R the second previous event and AR both flags. Every model predicts exactly the same targets at the final two positions of each window. Remote-word length is not added as a separate control. Joint-model losses can reflect sparse cells, so failure of AR to help does not prove conditional independence.

## 4. Results

### 4.1 Raw prediction and conditional references answer different questions

E103 found negative average EDGE gains in both broader controls. E104 retained only repetition zero and shuffled target outcomes within exact c strata, separately in fit and evaluation, preserving the baseline counts while refitting EDGE. There are 99 references; the displayed conservative rank includes the observed configuration and ties. The 960 evaluation observations per source pool five fold-specific draws, not the full repetition set. These are finite conditional comparisons, not new independent p-values or generated coherent documents.

| Source | Actual gain | Reference mean | Rank numerator | Denominator |
|---|---|---|---|---|
| IT_EVA | 0.129462 | -0.047459 | 1 | 100 |
| IT_STA | 0.066656 | -0.062579 | 1 | 100 |
| ZL_EVA | 0.104924 | -0.049531 | 1 | 100 |
| ZL_STA | 0.073029 | -0.059764 | 1 | 100 |
| LA | -0.097707 | -0.119453 | 18 | 100 |
| EN | -0.066455 | -0.118736 | 1 | 100 |

English illustrates the distinction: its raw gain is negative, yet it ranks ahead of its conditional references. Latin does not achieve the same extreme rank. Individual fold results vary. Subtracting a reference mean is a diagnostic contrast, not an unbiased correction for information or a proof of language specificity.

### 4.2 Positive and negative contributions cancel

E105 pools all 80 native development draws, with 15,360 scored boundary occurrences per configuration. Positive and negative sums divided by the same denominator exactly conserve the net gain. These are contributions of observations under a fixed fitted model, not effects of removing a rule.

| Configuration | Positive contribution | Negative contribution | Net gain |
|---|---|---|---|
| IT_EVA | 0.281214 | -0.180545 | 0.100670 |
| IT_STA | 0.248122 | -0.195773 | 0.052349 |
| ZL_EVA | 0.282754 | -0.185850 | 0.096903 |
| ZL_STA | 0.258435 | -0.199204 | 0.059232 |

The y/q pair is prominent in both representations, but some cells lose. Dividing a prominent contribution by the net gain can mislead, particularly when cancellation makes a cell exceed the net. We therefore make no claim that a percentage of a mechanism has been explained.

### 4.3 A compact event predictor retains useful performance

E106 uses the same 80 draws and all three boundaries: 1,536 fitting and 192 evaluation observations per draw, totaling 15,360 evaluation occurrences per configuration. Each number below is mean bits per scored boundary.

| Configuration | CTX - QY | CTX - YEND | CTX - EDGE | QY - EDGE |
|---|---|---|---|---|
| IT_EVA | 0.050811 | 0.068069 | 0.100670 | 0.049859 |
| IT_STA | 0.046512 | 0.032809 | 0.052349 | 0.005837 |
| ZL_EVA | 0.056584 | 0.077266 | 0.096903 | 0.040319 |
| ZL_STA | 0.053659 | 0.045770 | 0.059232 | 0.005572 |

QY improves on CTX in every source-fold mean. Full EDGE adds substantially more in EVA than STA; STA fold signs for the added benefit are mixed. Unit representation changes the size of the residual. QY is a normalized predictor, not a subtraction of the y/q cell from the full-model attribution.

### 4.4 The immediate neighbor is more predictive on matched targets

E107 uses only the final two targets: 1,024 fitting and 128 evaluation observations per draw, totaling 10,240 evaluation occurrences per configuration. Its levels must not be directly subtracted from E106 as if only the predictor had changed.

| Configuration | CTX - A | CTX - R | R - A | A - AR |
|---|---|---|---|---|
| IT_EVA | 0.053990 | -0.000731 | 0.054721 | -0.004204 |
| IT_STA | 0.048938 | 0.001017 | 0.047922 | -0.003926 |
| ZL_EVA | 0.053031 | 0.003499 | 0.049532 | -0.002249 |
| ZL_STA | 0.049773 | 0.004552 | 0.045221 | -0.001985 |

A beats CTX and R in every source-fold mean. Remote gains are small and not uniformly zero. AR loses to A on aggregate in every configuration, although some ZL fold results favor AR. These observations localize a predictive benefit under this model and budget; they do not establish a memoryless historical process.


Figure 1. Dots show the five reused development-fold means; bars show pooled means. The two panels share a scale. No confidence interval or independence claim is implied.

### 4.5 Fixed copying trajectories do not match this diagnostic

E108 reuses BASE and NO_SPECIAL original-Java trajectories with seeds 19 and 55, fitting one and evaluating the other in both directions. Sixteen draws per direction yield 2,048 evaluation occurrences per row. No new generation occurred. The internal initialization remains manuscript-informed. NO_SPECIAL changes one branch, but diverged trajectories are not paired counterfactual outputs.

| Configuration | CTX - A | R - A | A - AR |
|---|---|---|---|
| BASE_19_to_55_EVA | -0.000083 | -0.000958 | -0.000314 |
| BASE_19_to_55_STA_IT | 0.000625 | -0.000568 | -0.000366 |
| BASE_19_to_55_STA_ZL | 0.000625 | -0.000568 | -0.000366 |
| BASE_55_to_19_EVA | -0.000827 | -0.001194 | -0.001113 |
| BASE_55_to_19_STA_IT | -0.001227 | -0.001632 | -0.000850 |
| BASE_55_to_19_STA_ZL | -0.001227 | -0.001632 | -0.000850 |
| NO_SPECIAL_19_to_55_EVA | -0.008154 | -0.002393 | 0.002207 |
| NO_SPECIAL_19_to_55_STA_IT | -0.003717 | 0.000252 | -0.000167 |
| NO_SPECIAL_19_to_55_STA_ZL | -0.003717 | 0.000252 | -0.000167 |
| NO_SPECIAL_55_to_19_EVA | -0.006483 | -0.003359 | -0.001037 |
| NO_SPECIAL_55_to_19_STA_IT | -0.007110 | -0.004703 | 0.000359 |
| NO_SPECIAL_55_to_19_STA_ZL | -0.007110 | -0.004703 | 0.000359 |

The registered native-minus-generator contrasts are all positive for adjacent gain and the A-over-R advantage. STA_IT and STA_ZL produce identical units on these generated pools; duplicate rows document compatibility, not replication. Only two seeds and fixed settings were tested. This rejects a match for the sampled configurations under this diagnostic, not the entire copying family.

## 5. What follows and what does not

**Observation:** consistent local predictive structure survives witness and unit changes in these adaptive development analyses. Signed loss, conditional reference ranking and restricted-model gains answer different questions. Specific copying trajectories fail a local diagnostic.

**Inference:** a small local event relation is a useful constraint on proposed models. Any mechanism seeking to explain these data should account for it under an explicitly comparable representation and evaluation design.

**Unresolved hypotheses:** language, spelling conventions, layout, segmentation, copying and mixtures remain possible explanations. This analysis neither assigns sounds nor identifies semantic content. It also does not demonstrate replication across Currier varieties; witness replication is a different axis. Our Hebrew/final-form and juniper clues remain separate research hypotheses.

## 6. Publication and next-evidence gates

The contribution is not yet ready for a novelty claim or submission. Required work includes a focused comparison with full prior methods, access to the missing copying article, independent human review, explicit authorship, and source/code redistribution review. Statistical gates include adequate historical controls and a prospective evaluation with predeclared endpoints, group units and limits on interpretation. A small future holdout cannot erase the adaptive history of the training work.

The preferred next branch is evidence acquisition and corpus readiness, beginning with the unresolved Arabic medical-source structure gate. It could broaden comparison evidence without opening native holdouts, but only if natural source units and eligibility can be established without inventing them from model outcomes. A transport test across manuscript strata remains a separate candidate and needs an exposure-aware plan. Native local predictor and generator tuning stay closed.

## 7. Reproducibility

The [E110 protocol](../../../experiments/E110_methods_synthesis_protocol_v1.md) fixes table families and selectors before compilation. Numeric cells contain exact source hashes, selectors, values and display rounding. [Validation](../../../results/E110/v1/validation.json) replays the compilation independently; it does not rerun sealed model analyses. Original per-experiment verification and negative results remain preserved. No external publication, cloud resource or long-running job is involved.

## References

[1] Currier, P. Papers on the Voynich Manuscript. 1976 seminar papers, Guy/Reeds January 1992 transcription. [Retyped primary text](https://www.voynich.nu/extra/img/curr_main.pdf).

[2] Reddy, S. and Knight, K. What We Know About The Voynich Manuscript. 2011. [ACL W11-1511](https://aclanthology.org/W11-1511/).

[3] Smith, Emma May and Ponzi, Marco. Glyph Combinations across Word Breaks in the Voynich Manuscript. Author preprint internally dated July 2018; related journal article 2019. [Preprint](https://agnosticvoynich.files.wordpress.com/2019/06/glyph-combinations-across-word-breaks-in-the-voynich-manuscript-preprint.pdf).

[4] Bowern, C. and Lindemann, L. The Linguistics of the Voynich Manuscript. September 2020 author preprint; published 2021. [Preprint](https://lukelindemann.com/docs/annual_review_2020.pdf).

[5] Rozanova, Liudmila and Temerev, Alexander. A Glyph Is Not a Letter, a Token Is Not a Word, a Space Is Not a Space: What the Units of Voynichese Are Not. 2026. [arXiv 2608.17096v1](https://arxiv.org/abs/2608.17096v1).

[6] Timm, T. and Schinner, A. A possible generating algorithm of the Voynich manuscript. Online 2019 / volume 2020. [DOI](https://doi.org/10.1080/01611194.2019.1596999). Full text not read in this audit.
