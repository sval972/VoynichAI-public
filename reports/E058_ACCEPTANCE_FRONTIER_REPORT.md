# E058 - Saved-score acceptance tradeoffs

## Plain-language explanation

The earlier failures are not just an overly demanding rule asking for perfect accuracy. Correct and misleading matches overlap in distance. Even if we look at the answers afterward and choose the most favorable cutoff, the main frequency model can safely accept only4 of32 evaluation samples without either accepting a wrong known-language answer or accepting an answer when the true language is absent.

To accept24 correct samples with that model, the cutoff also accepts5 wrong known-language answers and9 of32 deliberately missing-language cases. Those are two separate kinds of errors, not14 independent failed texts. A promising artificial-abjad combination does better, but still accepts3 wrong known-language answers and6 missing-language cases at the same24-correct target.

This audit does not supply a new usable cutoff: choosing one after seeing the answers is optimistic. It tells us where the simple statistical fingerprint runs out of discrimination. We will preserve these results and shift effort toward experiments that distinguish mechanisms, instead of adjusting spelling rules until a preferred language wins.

## Exact post-outcome audit

[Protocol](../experiments/E058_saved_score_frontier_protocol_v1.md), [registration](../data/metadata/E058_preregistration.json), all curves. No corpus feature or model was recomputed. Sixteen saved configurations from E056/E057 are audited separately on calibration and evaluation, giving32 curves. All original thresholds remain unavailable; none is replaced or deployed.

At each exact score boundary, uniquely nearest decisions with distance at or below that boundary are accepted. Equal-distance events enter together. Rank ties and unscorable queries never accept. Reject-all is retained. Correct known-language, wrong known-language and absent-language false acceptance are separate categories; each scenario retains its original16/32 query denominator. Query-ID sets make every step inspectable.

The zero-error ceiling is the greatest number of correct acceptances possible while keeping both error categories at zero on these same observed examples. It is an optimistic in-sample bound, not a calibrated expected accuracy. The75% target is a descriptive convention frozen for this audit, not a revised success criterion.

## Evaluation results

Every row has32 original queries; the target is24 correct acceptances. The last column gives known-wrong acceptances / absent-language false acceptances at the earliest threshold attaining24 correct. Unreachable means the fixed rankings never contain24 correct predictions.

| Saved configuration | Correct-rank ceiling | Zero-error correct ceiling | Errors at24 correct: known / absent |
|---|---:|---:|---|
|E056 PRIMARY|21|0|Unreachable|
|E056 FINAL_FOLDED|16|1|Unreachable|
|E056 ABJAD|24|8|8 / 31|
|E056 LITERAL|20|0|Unreachable|
|E057 PRIMARY|PARTITION|16|1|Unreachable|
|E057 PRIMARY|FREQUENCY|27|4|5 / 9|
|E057 PRIMARY|COMBINED|24|6|6 / 14|
|E057 FINAL_FOLDED|PARTITION|14|1|Unreachable|
|E057 FINAL_FOLDED|FREQUENCY|24|4|8 / 23|
|E057 FINAL_FOLDED|COMBINED|23|2|Unreachable|
|E057 ABJAD|PARTITION|22|8|Unreachable|
|E057 ABJAD|FREQUENCY|27|3|5 / 7|
|E057 ABJAD|COMBINED|29|17|3 / 6|
|E057 LITERAL|PARTITION|14|2|Unreachable|
|E057 LITERAL|FREQUENCY|27|1|5 / 11|
|E057 LITERAL|COMBINED|24|2|6 / 16|

The PRIMARY E057 combined model can accept at most6/32 with both error categories zero; reaching24 correct incurs6 wrong known-language acceptances and14 missing-language false acceptances. Its added partition signal is not uniformly beneficial. The ABJAD combined sensitivity has an oracle zero-error ceiling17/32, but this favorable row was not selected as a new main detector. E056 PRIMARY has zero such correct acceptances: a misleading event appears before any safely accepted correct event.

Calibration curves are preserved in full. For example, E057 ABJAD combined has an oracle zero-error ceiling11/16 there, compared with17/32 on evaluation. These thresholds are separate optimistic summaries, not evidence that a calibration cutoff transfers. We do not aggregate maxima across panels or present these dependent block counts as confidence levels.

## Verification and decision

Eight scientific tests pass. A separate brute-force acceptance implementation reconstructs all32 curves,1,316 exact threshold boundaries and70,272 scenario decisions; monotonicity, tied events, target feasibility and every query set agree. All1,862 prior hashes remain intact. [Validation](../results/E058/v1/validation.json). No native text, GPU/Azure or active job.

This narrow family retains partial language information but does not justify a Voynich language identification. It is not a refutation of all language classifiers, all arbitrary-anagram encodings, Hebrew, or Hauer-Kondrak's distinct implementation. Close these normalization/weight/threshold variants. [E059 design](../experiments/E059_design_brief.md) consolidates the evidence and prioritizes a mechanism-discriminating next study, while keeping source gaps and paper-readiness limitations explicit.
