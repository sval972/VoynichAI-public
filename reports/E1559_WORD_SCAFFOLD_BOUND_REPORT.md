_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1559 — repeats exceed fixed body-law capacity after supplying word scaffolds

## Plain-language explanation

**Question.** Could the earlier repeat deficit be explained by word lengths and endpoint signs, without an additional constraint on word interiors?
**Approach.** Give the model each current word's exact length, first sign and last sign, along with the first retained word. Keep the original six spelling laws and their fits. Calculate the largest probability any history-dependent choice among their conditional interior-spelling laws can assign to repeating a word already seen on that line. Word interiors and the future word list are not supplied.
**Finding.** Observed repeats still exceed this maximum on average in both transcriptions. The group sensitivity ranges both clear the original margin of two extra events per 1,000 targets.
**Why it matters.** Under these six fixed body laws, simply allowing an arbitrary mechanism to choose lengths and endpoints does not remove the repeat constraint. This makes the limited structural finding more specific than the earlier full-word bound.
**Limitations.** No specific memory or copying cause is established. Different body laws, richer latent word distributions, transcription/spacing and selection remain outside the tested family. Scaffolds and word counts are given freely: this is no complete generator or improved full-word model. The sources are related, heavily reused TRAIN evidence, not independent confirmation. No language, sound, meaning or certified intermediate breakthrough.
**Next step.** Review the completed cycle, then freeze an unchanged transport on the standing 17 reused VAL groups using only the existing authorized ledgers and full-TRAIN parameters. That would test stability beyond the current fitting/query population; it would still not be pristine confirmation.

## Frozen evidence

**GROUP_ROBUST_SCAFFOLD_BODY_OBSTRUCTION, AUDIT_PASS**, freeze `e5b8d1073a07c1695d1a160b2493d316dff3dd45`. One event per later target if its literal word occurred anywhere earlier in the retained tail; multiple earlier copies never multiply the event. Actual manuscript word1 unused; first retained word and current length/first/last supplied. No future body or line wordbag.

Equal physical-group gap per1,000 ORIGINAL later-tail targets; 2,000 fixed-fit group draws per view, seeds1559000/1569000. Central95 ranges describe group sensitivity and are not selection-adjusted probabilities, p/e-values or guaranteed stochastic rejection.

| View | Lines / groups | Tailwords / later targets | Observed events | Maximum upper expected events | Equal-group gap [central95 range] | Negative groups |
| --- | --- | --- | ---: | ---: | --- | ---: |
| ZL | 682 /43 | 5,000 /4,318 | 175 | 146.784103 | 8.460900 [3.325553,14.427650] | 13 |
| IT | 1,575 /45 | 12,676 /11,101 | 472 | 393.473275 | 6.244051 [3.160765,9.299662] | 12 |

Both means and BOTH lower bounds exceed2. All2257rows/17676words/88view-specific groups and negative cases remain. Scaffolds fully supply length1/2 spellings at289ZL/868ITtargets; these are retained with zero additional body information, not selected out of denominators. Native maximum admitted wordlength13, no clipping. Separate transcription witnesses stay separate and are not independent historical observations.

## Mechanism claim and prior boundaries

The bounded family may choose a scaffold by any unspecified rule and select one of the six conditional body laws using arbitrary observed history/scaffold information. It may not then replace the conditional body draw with an arbitrary remembered word. Its internal spelling probabilities are fixed G_A/B, lexical-partition L_A/B and HALF empirical C_A/B, with original other-fold fitting. Neither a distribution over scaffolds nor word counts is explained or charged. This cannot rehabilitate E1549/1550's full-word models, whose length/final-sign predictions remain as previously tested.

E1334's given-length adjacency forecast, E1335's inventory-conditioned expectations, E1482's conditional scores, E1498's WORD/LENGTH comparison and E1510/E1517's support failures remain distinct. This uses no wordbag, swaps, movable subset, lower gate or new strength/context/profile. Their scopes remain closed. E1558's uncertain-gap nonextension also remains; this study returns to the original strict population, not a selected spacing policy. No claim of globally novel recurrence or a unique explanation is warranted.

## Probability calculation and verification

Stopped order2 forward-first-sign DP and independently written backward-last-sign bridge DP sum over ALL finite strings of each current scaffold, including first-row and EOS. The lexical denominator combines exact finite fitting-word corrections with constant-g0 outside-vocabulary mass; no lexicon truncation, new root, gate or fit. HALF empirical normalizers include full-word flag counts. Normalizers, raw remainder subtraction witnesses, mathematical nonnegative intersections, G arrays, original fits/priors/count/class digests and every target probability bound are retained.

Original pre-freeze checks passed468exact tiny enclosures, unique seen-set and deterministic shortword checks, role/fold barriers and paired bootstrap/JSON. The owned controls were strengthened from equal to distinct classes, and normalizer receipts were added before final qualification(.551s), with all successful versions retained. The sole fixed25symbol/L32DP size witness took1.760/1.714s,47/42MiB, below45s/512MiB. Subsequent changes affected only owned controls and saved normalization metadata, not that DP function; no timing retry.

A code review after native producer completion noticed the original tiny rows depended only on the last context sign. An explicitly after-freeze, source-free addendum tested genuinely different order2 laws, prior2/7 and gate.375, all strings throughL6: **576exact enclosures PASS**, positive penultimate-sign sensitivity, seen-mass agreement 2.22e-16,.400s. This additional verification is not mislabeled prospective qualification and supplies no new manuscript evidence. Frozen native code, fits, inputs, thresholds and completed results were untouched; no source or result archive was opened by this check.

