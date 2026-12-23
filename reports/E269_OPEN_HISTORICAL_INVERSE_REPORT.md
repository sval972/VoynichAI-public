_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E269 — Open vocabulary raises historical recovery to 95/100, while widening support for perturbed strings

2026-10-04. All three registered descriptive predictions and independent scientific checks **PASS**. OPEN_M2 recovers 94/100 editorial forms, and the fixed lexical/character mixture 95/100, compared with the sealed E268 frequency vocabulary's 87/100. Every previously absent-vocabulary true word now has positive posterior. **These are the same adaptively reused historical pilot words under a learned known writing channel and source identity, not Voynich readings or an independent test.**

## Why extend the source

E268's finite vocabulary excluded eleven correct answers by construction and had one ≥99% wrong original mode per prior. E269 keeps the five sealed FULL_POSITION abbreviation channels and all 100 targets / 300 original, permuted and sentinel observations unchanged. No fit, spelling, permutation, sign or target is repaired. Only the canonical source is extended, using each fold's training expanded word counts.

OPEN_M2 is a Unicode order-two source with additive 1/10 smoothing and an explicit end-of-string event. Exact case, combining/private-use signs and punctuation are retained. None marks BOS/EOS internally, so real '$' and '^' characters are not repurposed. The alphabet is exactly the training canonical codepoints; unfamiliar letters are not silently folded. Every source row normalizes and has positive EOS lower bound, so complete word probability is proper and generates its own length, including an empty word.

LEX90_M2_10 is fixed before outcomes: 9/10 of the old count-plus-1/2 vocabulary source plus 1/10 of OPEN_M2. Both component sources normalize, as does their mixture. No smoothing, mixture weight or order search was performed.

## Complete inversion, without supplied length

The inverse graph matches each observed raw prefix against literal actions inside the canonical alphabet and every training marked surface/expansion action. All actions consume nonempty raw strings and emit nonempty canonical strings, giving finitely many preimages. Canonical length is bounded by maximum learned expansion length times observed length; this is a consequence of the channel, not the held answer's length.

Canonical prefixes and complete strings are deduplicated. A complete word's source probability is applied once, while the conditional writing channel sums all action paths yielding its observed surface. This avoids inflating a text's prior because several segmentations produce it. Complete whole-word masses then give evidence, modes and length posteriors. The decoder never receives target text, true length or known-word membership.

Caps of 100,000 full candidates / 150,000 prefix states were frozen; none was reached. The largest observation had 3,600 positive canonical candidates. Resource exceptions would leave gates unscored rather than create a truncated posterior or false zero support.

## Original-word results

All denominators include every one of the 100 old pilot words. The old 87/100 frequency result is reused paired evidence, not a new fit or additional independent sample. Support means possible under the model, not correct.

| New prior | Exact /100 | Supported /100 | Old absent truths now positive | True word not a candidate | Wrong original mode ≥99% | Mean true-word posterior |
|---|---:|---:|---:|---:|---:|---:|
| OPEN_M2 | 94 | 100 | 11 / 11 | 1 | 0 | 0.891597 |
| LEX90_M2_10 | 95 | 100 | 11 / 11 | 1 | 1 | 0.932980 |

Both priors include all eleven previously missing true words. One original true word still has no channel preimage; no source-alphabet gap occurs among these targets. All raw originals are supported, so positive evidence alone would miss that problem. The mixture meets the ≥87 exact and ≤1 high-confidence-wrong predictions; the latter passes by equality and is not a calibrated safety guarantee. Five mixture and six OPEN_M2 errors remain.

Full candidate/source/channel/evidence/posterior values are exact Fractions. The displayed mean true-word posterior is a floating aggregate of those retained exact per-case values. Research tools permit long integer serialization for their own pinned artifacts; a PowerShell summary display could not parse a reused large exact integer and was read with Python instead. No scientific value or artifact was rounded or replaced to accommodate that display.

## Broader support also accepts altered strings

Thirty-three fixed permutations are identical to their originals and remain reported. **All 67 actually altered strings receive positive evidence under both new priors**, compared with only four under the old finite vocabulary. Thirteen altered strings have ≥99% whole-word posterior under each new prior. A permutation can accidentally be another meaningful word; these are not guaranteed semantic negatives. They still demonstrate that broad source support and concentrated reading probability are insufficient tests of meaning or historical mechanism.

Every sentinel-appended query has zero evidence under both priors. U+10FFFD is absent from the fitted source/marker output system, so this checks support arithmetic rather than language understanding. No posterior cutoff or language acceptance rule is adopted.

## Scientific verification and preservation

All 32 fixtures pass. A pre-registration fixture initially omitted the valid bbbb reading of zz from two z→bb actions; the engine was correct. The failed test version and explanation remain archived, and only the expectation changed before freezing or historical fitting.

Independent brute-force checks cover 16,686 raw/canonical pairs and all 312 toy inverse requests. For both source priors, 510 complete-word/surviving-prefix cases account for mass exactly one. Independent source counters reconstruct all five fits and 6,861 seen contexts, their conditional normalizations and positive EOS bounds. An independent DFS visited-state graph agrees with production prefix sets, and separate source/channel arithmetic reproduces all 20,353 historical candidate checks and 600 complete evidence/posterior/length/mode/truth records. All predictions and prior seals agree. This validates the declared abstraction, not the historical edition against images or any native script assignment.

Primary 35.13 seconds; independent audit 62.09 seconds, no physical storage events. No new source, native/protected corpus, GPU, Azure, reset, publication or researcher contact.

## Decision and next step


## Plain-language explanation

**Question.** Can we recover abbreviated words that were missing from the model's learned word list?

**Approach.** We added a model of character sequences that can propose new words and decide when they end. We tested it alone and in a fixed mixture with the old word list, keeping the same hidden answers.

**Findings.** Recovery rose from 87 to 94 or 95 of 100 words. All eleven missing words became possible answers.

**Limitations.** The broader model also found answers for every altered string, sometimes with very high confidence. We know the historical abbreviation system from training pairs; we do not know Voynich's system. Five answers are still wrong in the better mixture.

**Next step.** Check whether the model predicts original written strings better than simpler alternatives, while pursuing independent evidence about manuscript signs and meanings.
