# The witness gap is small on common loci

4 November 2026. Cycle 75 block 2. E1446 frozen at `5e0ddde5d2`.
SMALL_MATCHED_GAP, AUDIT_PASS.

## Plain-language account

The preceding test found that a word ending in `y` helped
predict the next `q` more clearly in IT than in ZL. IT also
covered many more junctions. We took the original saved scores
and kept only manuscript locations where both transcriptions had
usable scores. Each location then counted equally within its
physical group. The individual words kept their own witness and
positions.

On those shared locations, the difference between witnesses
was small. The reduction from the earlier gap is uncertain,
and neither witness's gain is clear on the shared locations
alone. This shows why coverage and weights matter to the
comparison. It does not establish that either transcription
records the cue more accurately.

## Observations

There were 249 shared loci across 35 groups. They include 95
with different word counts and 154 rejected by the local
spelling mask. They contributed 979 ZL and 1,030 IT supported
targets. All original 1,007 ZL and 8,017 IT numeric scores
entered the denominator check.

| IT minus ZL contrast or component | Bits per target | Paired 95% interval |
|---|---:|---:|
| Original full gap, descriptive | .04216 |  |
| Common-group gap | .03150 | [−.01780, .10202] |
| Common-locus gap with native target weights | .00109 | [−.00980, .01001] |
| Common-locus gap with equal locus weights | .00435 | [−.00392, .01268] |
| Difference from restricting to common loci | .03041 | [−.01925, .10128] |
| Difference from equal locus weights | −.00327 | [−.01039, .00299] |
| Combined change from common groups to equal loci | .02714 | [−.02149, .09719] |

Restricting to the common physical groups changes the original
point gap by .01066. That step is descriptive because the
original means use different sets of groups. The remaining
changes are paired across common groups. The components
telescope in the fixed reweighting order.

The final gap passes the [−.02,.02] small-gap rule. The paired
change misses the attenuation rule. The final individual gains
were .00254 [−.07889, .06364] for ZL and .00689
[−.07490, .06862] for IT. Thus the small difference between
witnesses does not establish a gain in either. The alternate
rational accumulation and group bootstrap reproduced the
identity joins, denominators and summaries. Two numeric
TRAIN passes closed without opening corpus frames.

## Inference and next decision

Shared loci have a small witness gap under the fixed weighting.
The direction of the estimated reduction is consistent with a
coverage contribution, but the data do not establish the size
of that contribution. Native target positions can still differ
within a shared locus. This falls below the intermediate
breakthrough standard.

Close this reweighting scope. Screen a different manuscript
prediction about the same boundary cue. E1109 conditioned on
the following word's exact remainder while testing q placement.
Ask whether the association survives conditioning instead on
the previous word's exact remainder while testing terminal y
placement. A rule operating at the boundary predicts a
residual association under this one-sided control. An account
based entirely on which preceding bases are used predicts
none. Check earlier terminal and two-sided tests first. The
outcome cannot identify which sign was chosen first.
