# E1486 — Restricting the copied pair to neighbors did not improve prediction

5 November 2026, cycle 82 block 3. Freeze `6706aeb242`.
UNRESOLVED, independent AUDIT_PASS. Both joint criteria fail.

## Plain-language account

We asked whether a single copying/editing event predicts better
when it links immediate neighbors rather than any pair of words
on the line. Every rival already shared the same spelling profile.
Both pair models used the same edit rule, maximum of one event,
fitting budget and individual-word probabilities. The comparison
therefore changed the pair's possible locations.

The neighboring-pair model had lower average scores than the
anywhere-pair model in both transcriptions, although uncertainty
ranges include zero. It did not meet the required gain on unfamiliar
words. Its generated literal-repeat rate was closer to observation,
but it still produced far too few one-sign variants, both overall
and at neighbors. Moving the event to neighbors does not rescue
this particular copying/editing law.

This is a bounded negative result for one proposed production
rule. It neither proves that copying is absent nor establishes
that resemblance is independent of distance. The study uses
adaptively reused TRAIN in related transcriptions, with supplied
tail counts and transcription-defined words. It provides no
language, reading, historical copying direction or certified
intermediate breakthrough.

Park further location/strength versions of this single-pair
proposal. A different next question concerns word formation:
whether the next sign depends on signs earlier in the same word
after its last two signs are accounted for. That needs a separate
candidate decision and full probability/conditioning controls.

## Complete frozen score results

Equal-physical-group bits per literal word, with paired 95%
descriptive resampling ranges. The primary ADJACENT criterion
required gains over ANYPOS and PROFILE exceeding .01 with
positive lower endpoints in ALL and NOVEL in both witnesses.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| ADJACENT−ANYPOS, ALL | −.006964 [−.018215, +.002264] | −.004640 [−.011053, +.001062] |
| ADJACENT−PROFILE, ALL | +.008110 [−.000226, +.019476] | +.005522 [+.000750, +.010882] |
| ANYPOS−PROFILE, ALL | +.015074 [+.001879, +.030888] | +.010162 [+.001787, +.019652] |
| ADJACENT−ANYPOS, NOVEL | −.002090 [−.018114, +.009861] | −.000131 [−.020402, +.013544] |
| ADJACENT−PROFILE, NOVEL | +.000827 [−.009337, +.018981] | −.001445 [−.007574, +.009149] |
| ANYPOS−PROFILE, NOVEL | +.002917 [−.014725, +.026505] | −.001314 [−.018048, +.020398] |

ANYPOS's point scores reproduce E1483 at 1e−12. Its different
resampling seed produces different intervals. Neither directional
superiority nor equivalence of the two graph laws is established.
The diagnostic ANYPOS gain cannot replace ADJACENT's failed rule.

## Generated resemblance

Equal-group means over 39 complete cohorts per law. Unordered
rates use 1,000 original tail pairs; adjacent rates use 1,000
original neighboring pairs. A substitution requires equal length
and exactly one differing sign, excluding insertions/deletions.

| Witness / law | All repeats | All substitutions | Adjacent repeats | Adjacent substitutions |
| --- | ---: | ---: | ---: | ---: |
| ZL observed | 9.276 | 19.655 | 11.987 | 20.688 |
| ZL PROFILE | 5.934 | 10.298 | 6.044 | 10.138 |
| ZL ANYPOS | 12.212 | 10.471 | 13.563 | 10.371 |
| ZL ADJACENT | 9.070 | 10.328 | 13.750 | 10.214 |
| IT observed | 9.843 | 17.847 | 11.241 | 21.228 |
| IT PROFILE | 6.009 | 10.931 | 5.998 | 11.143 |
| IT ANYPOS | 11.658 | 10.986 | 13.373 | 11.210 |
| IT ADJACENT | 8.109 | 10.968 | 12.303 | 11.255 |

ADJACENT meets the unordered literal-repeat envelope/mean-distance
condition in both views. Its unordered substitution envelopes
[6.968, 16.186] ZL and [8.874, 14.203] IT remain below observation.
Its adjacent substitution envelopes [5.577, 18.887] and
[6.500, 17.678] also remain below observation. All three laws
fail joint generation. A closer repeat mean is not a repaired
model of the observed resemblance.

## Support, verification and exposure

Both support gates passed before fitting either witness. ZL has
117 adjacent repeat/substitution events on 101 event-bearing
distinguishing lines in 31 groups. IT has 282 on 245 lines in
39 groups. The gate compares unweighted graph event fractions;
it is not an estimated locality effect. All 682/1,575 original
lines, 5,000/12,676 words and 1,300/2,557 unfamiliar words remain,
including nondistinguishing and two-tail-word lines.

Before native reads, complete finite-sequence checks verified
normalization, every word marginal, prefix integration, the m=2
identity at equal weights, zero copying and exact ANYPOS reduction
to E1483. Both complete owned executions agreed. The initial
owned comparison failure on equal negative infinities is retained;
explicit equality corrected that test before registration.

Each native phase required the explicit current forty-character
Git commit and verified its code, protocol, qualifier and
registration bytes before any started receipt or source read.
This freeze preceded production; E1485's deviation remains separate.
Producer took 30.54 seconds; auditor 36.82 seconds. All twenty
graph-mixture optimum certificates passed. Each graph's fitted
identity weight is zero; a rejected substitution proposal can
still retain the original word. The fitted adjacent event weight
is .025–.037, versus .059–.089 for ANYPOS across the ten fits.

All six derived TRAIN passes and ten completed-fold checkpoints
per phase are closed. All 234 cohort hashes and exact group counts
agree; rates were recomputed from those integers. First-tail
contrasts are zero and score decompositions reconcile. No old
native phase, protected, raw, image or external input was opened.
No parameter, distance, event-type or source rescue is selected.

[Protocol](../experiments/E1486_COPY_LOCALITY_PROTOCOL.md) ·
Exposure and closure
