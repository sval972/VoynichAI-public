# E263 — The fixed abbreviation proposal does not beat its simpler rivals

2026-10-04. All probability/correctness checks **PASS**; all three registered descriptive predictions **FAIL**. The fixed proposed abbreviation A=f→te/p→ke makes a small prediction gain over RAW in ZL but worsens token-weighted IT prediction. The reversed abbreviation and both simple allograph counterfactuals beat A in each witness. No historical representation, character equivalence, sound or language is adopted.

## A fair probability question

E262's context/whole-token compatibility was mixed. This comparison asks whether each fixed representation predicts the same original observed strings on folios excluded from that training fold, including the cost of choosing an abbreviated versus full spelling. Comparing expanded strings alone would omit that uncertainty.

RAW retains original EVA. ABBREV_A expands f→te/p→ke; ABBREV_B reverses those pairings. ALLOGRAPH_A maps f→t/p→k; ALLOGRAPH_B maps f→k/p→t. These are abstract typed-string hypotheses, not independently verified graphic units. Whole tokens containing literal cth/ckh/cfh/cph are excluded from the corrected E262retained subset, identically for all candidates. The mathematical transformation is globally defined on lowercase strings, so generated bench-like strings are allowed even though physical ordinary-gallows behavior is not being modeled comprehensively.

Original five E005 TRAIN development folds remain unchanged. For each witness/fold, only other eligible TRAIN folios fit the models. Order2canonical character probabilities have additive1/10smoothing, separate original line-FIRST/OTHER roles and explicit EOS. RAW has26letters plusEOS; transformed alphabets24plusEOS. EOSgenerates length; no target length is supplied.

For each canonical piece, a normalized spelling channel chooses compressed/full form from training-only Beta(1/2,1/2)counts by role, piece, token-start/internal position and next canonical character/EOS. Unseen contexts back off to pooled training piece counts. It may condition on the complete generated canonical token; this is a declared proper generative factorization rather than test fitting or a supplied-length oracle.

The surface probability is Pcanonical(expand(x))*Psurface(x|expand(x)). All spelling choices are charged. Unique deterministic expansion plus normalized emission and positive EOSbounds establish a proper probability distribution over complete strings; they do not establish a historical writing system.

## Complete fixed-model comparison

Lower mean bits means better prediction of the unchanged original surface strings.

| Fixed candidate | ZL token mean | ZL equal-folio mean | IT token mean | IT equal-folio mean |
|---|---:|---:|---:|---:|
| RAW | 11.816046 | 12.097343 | 11.549355 | 11.914841 |
| ABBREV_A | 11.767747 | 12.065166 | 11.555977 | 11.903861 |
| ABBREV_B | 11.763154 | 12.048414 | 11.551272 | 11.908571 |
| ALLOGRAPH_A | 11.737912 | 12.024200 | 11.512240 | 11.864774 |
| ALLOGRAPH_B | 11.753681 | 12.039381 | 11.508959 | 11.873483 |

ZLhas3242eligible references across27groups;IThas8048across29groups,11290total. These are correlated views and reused developmental folds, not newly held-out confirmation. All19933original E262references are accounted for:8643excluded records/reasons retained. Every fold and group's predictions, canonical/channel contributions and model dimensions are saved.

A's ZLtoken improvement is about0.0483bits/token;ITworsens by about0.00662bits/token. Its IT equal-folio mean improves slightly, illustrating how weighting changes interpretation. A loses token prediction to the reversed abbreviation in both witnesses and to both simpler allograph candidates. A prediction gain by an allograph model still does not prove two handwritten signs are equivalent: these models also redistribute statistical capacity through a conditioned spelling channel.

All registered predictions require both witnesses and strict improvements; no favorable weighting or model was substituted after the outcomes. No statistical significance, historical posterior or mechanism acceptance criterion is claimed. The negative result applies to these fixed configurations, smoothing/features and eligible subset, not every selective abbreviation system.

## Independent scientific audit

All52scientific fixtures pass. Independent bitmask emission enumeration and separate character-index fitting agree on2728source-free canonical-word/model/role cases and8056variants, including mass1and exact canonical preimages. Native independent Counter tables/regexpiece recognition reconstruct all50fitted models and14319conditional distributions/EOSbounds. All11290reference/fold/role/exclusion records,169350exact canonical/surface/total probability Fractions, NLLs within1e-10and every group/aggregate/prediction agree. No production probability function is used by the native oracle.

Primary12.57s/audit47.72s, guarded/no physical storage events. All earlier sources/seals are intact. No corpus repair, external expanded transcription, protected validation/test/CAL/FINAL, GPU/Azure/reset/contact/publication was used.

## Decision and next work

Do not adopt the fixed Aexpansion or change reader/codebook targets. Retain it as an unestablished hypothesis with these negative predictions. Before interpreting small allograph gains, compare normalized candidate capacity with stronger RAWcontext controls and known-mechanism/nonsemantic controls under a new frozen question. Independently dated lexical evidence and physical-unit predictions remain separate requirements for decipherment; neither is supplied by prediction loss.

## Plain-language explanation

**Question.** Does treating the two symbols as abbreviations help predict other training pages better than simpler explanations?

**Approach.** We compared five fixed models on the same original spellings, charged for all spelling choices and checked calculations independently.

**Findings.** The proposed abbreviations did not win. Simpler character-variant models predicted slightly better, and the two transcriptions gave different improvement patterns.

**Limitations.** Better prediction is not a translation or proof of character identity. The pages are reused training material, and model flexibility may explain small gains.

**Next step.** Test that flexibility directly, while continuing the historical-name and physical-writing investigations.
