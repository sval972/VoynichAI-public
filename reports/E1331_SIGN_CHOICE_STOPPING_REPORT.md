_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1331 — Detailed sign choice led detailed stopping, with mixed uncertainty

4 November 2026. Cycle 52 block 1. Freeze `802a886a6a`.
Primary outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

The earlier continuation model had detailed rules for what happens after
a word begins. Those rules combine two decisions. One chooses the next
sign if the word continues. The other decides whether to continue,
emit a space, or end the line. We built two models that each keep the
detailed rule for just one of those decisions. They use the same broad
rules at word starts and get the same exact word lengths.

Detailed sign choice led detailed stopping by .479 bits per line in
ZL and .294 in IT. The ZL uncertainty range was positive, while the
IT range crossed zero. The two-transcription decision remained
unresolved. Detailed stopping by itself had slightly negative average
effects relative to broad position weights in both transcriptions.
This comparison gives a stronger point estimate for sign choice and
leaves the size and robustness of that difference open.

The laws were derived from IT training text and evaluated on 679
matched locations from the same manuscript in both transcriptions.
Knowing the lengths still allows stopping probabilities to influence
which spellings are predicted. This result identifies no physical
operation, language, reading, or intermediate breakthrough.

Next screen whether a class difference that depends only on the last
sign can recover the detailed sign-choice result while the two-sign
context law is shared across classes. Prior work on interior context
and direction must be checked before freezing a new comparison.

## Frozen results

Effects are bits per held-out line with equal physical-group weights.

| Contrast | ZL mean and 95% range | IT mean and 95% range | Pooled ZL / IT |
| --- | ---: | ---: | ---: |
| Choice minus stopping | .479358 [.135129, .813426] | .294401 [−.026551, .618903] | .357762 / .217035 |
| Choice minus broad roles | .431587 [.079172, .765477] | .269750 [−.072002, .610232] | .364484 / .227419 |
| Stopping minus broad roles | −.047771 [−.168665, .075225] | −.024650 [−.150762, .099590] | .006722 / .010384 |
| Full continuation minus choice | −.047071 [−.171689, .079755] | −.023849 [−.152269, .102166] | .008781 / .011942 |

Fifteen ZL and eighteen IT groups favored stopping over choice.
All 679 lines and 43 groups were retained. The old continuation-minus-onset
endpoint reproduced E1329 in every group, with means .277094 and .139817.
Those are absolute contrasts, while E1329's positive decision concerned
the change in the contrast after expanding fitting coverage.

## Verification and closure

The audit independently reconstructed all rows, their exact complementary
probability masses and the original count and length normalizers. It
verified the frozen role-weight margins and replicated all group scores
and paired draws. Forty-seven source-free checks passed. Producer time
was 57.34 seconds and audit time 38.34 seconds. The two compressed
aggregate packets total 707,299 bytes.

All ten exact derived TRAIN passes are closed. No new fit, original
annotation source, raw or protected material, image or external source
The secondary window was unavailable.
