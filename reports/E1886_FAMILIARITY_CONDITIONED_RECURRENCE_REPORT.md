# E1886 - Supplied familiarity leaves the adjacent-edit deficit

## In plain language

The previous spelling model invented too many unfamiliar words
in the body of lines and too few neighboring words that differ
by one sign edit. To test whether those errors were related,
we told two models in advance exactly which slots should contain
an unfamiliar word. Both reproduced those labels at every slot
and still generated too few similar neighbors. Getting familiar
words into the right slots is insufficient for these two
independent spelling models.

Exact repeats across different lines and line roles are less
clear. In one transcription the mixed model's simulations
covered the observed rate. In the other the rate stayed too
low. The next useful comparison tests a direct link between
neighbors against independent draws from the same stronger
spelling model. These are properties of recorded spellings.

## Frozen evidence

**FAMILIARITY_RECURRENCE_OPEN.** The support gate passed in both
witnesses. Represented familiarity matched literal familiarity
at all 5,000 ZL and 12,676 IT noninitial slots. Observed novelty
in body and final roles was reproduced exactly by both conditioned
laws in all 19 cohorts per law and witness.

| Measure | Witness | Observed | IID MIX median | LABEL MIX median / maximum | LABEL BASE median / maximum |
|---|---|---:|---:|---:|---:|
| Adjacent one edit | ZL | .04470 | .01614 | .02227 / .03772 | .02403 / .03326 |
| Adjacent one edit | IT | .04531 | .01908 | .02257 / .03379 | .02354 / .03176 |
| Cross-line cross-role exact | ZL | .00536 | .00209 | .00267 / .00740 | .00311 / .00464 |
| Cross-line cross-role exact | IT | .00695 | .00265 | .00298 / .00404 | .00321 / .00406 |

Adjacent edits meet the frozen persistent-deficit criterion
in both conditioned laws and witnesses. The exact-repeat
criterion fails jointly, and LABEL MIX meets that adequacy
screen in ZL only. This leaves neither recurrence metric
jointly adequate under LABEL MIX. It does not locate the
missing dependence or rule out all independent laws with
other observed or latent covariates.

Conditional MIX minus BASE on unfamiliar body words is
+1.62672 [1.20104, 2.14591] bits in ZL and +.92795
[.71060, 1.16411] in IT. For unfamiliar endings the gains
are +1.65282 [.91803, 2.45518] and +1.44649 [.95063, 1.96033].
Both views favor MIX on familiar finals. IT familiar body
favors BASE by .01897 bits, with MIX-minus-BASE range
[-.03022, -.00766]. Every model in this score comparison
has the recorded label as an input. Results use grouped
TRAIN folds in two readings of the same manuscript.

[Protocol](../experiments/E1886_FAMILIARITY_CONDITIONED_RECURRENCE_PROTOCOL.md)
and closure.

## Audit and closure

Independent AUDIT_PASS, maximum numerical difference 1.78e-15.
Producer 49.4 seconds and auditor 56.8. Verified source path
and checksum against both journals and verified output hashes.
Both exact TRAIN passes closed. No protected, raw, historical,
image or outside access.
