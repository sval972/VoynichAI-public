# E2078 — General spelling accounts for the matched beginning-family residual

## In plain language

Earlier, swapping the paired ends of words made
beginning-edit families require more independent starts.
One reason could be that the swapped versions are
generally implausible Voynich spellings. We trained the
existing complete spelling law on other physical groups.
For each legal pair it gave probabilities to the same
recorded and exchanged arrangements, using every original
word role and its repeat count. Neither training nor
scoring used the first word on a line or a page-specific
history for the scored page.

The general law identifies the recorded assignments
better than equal odds in both transcriptions. The
beginning-family residual shrinks from about four starts
per hundred comparisons to about one or two tenths. Both
residuals pass the predefined small-effect rule. The
tested word law accounts for the residual in this matched
comparison. Next ask whether the same spelling law can
produce the observed recurrence and relative forms in
sequence, with a copying rule that leaves whole-word
marginals fixed.

## Frozen evidence

Use equal weights for physical groups and 2,000 paired
resamples. Residuals are observed minus expected starts
per 100 fixed opportunities. Score gains are bits per
complete comparison including fixed opportunities.

| Witness | Equal-odds beginning residual [range] | Spelling-law beginning residual [range] | Complete score gain [range] |
| --- | ---: | ---: | ---: |
| ZL EVA | −3.754 [−6.033, −1.701] | −0.200 [−0.435, −0.022] | +0.392 [+0.241, +0.546] |
| IT EVA | −4.266 [−6.441, −2.205] | −0.088 [−0.367, +0.206] | +0.518 [+0.429, +0.600] |

All beginning and log-score gates pass. ZL has
1,089 opportunities in 32 groups, with 195
beginning-changing pairs in 14 groups and 977 legal
alternatives. IT has 5,171 in 39, with 1,127
beginning-changing pairs in 24 and 4,662 legal
alternatives. Supply matching uses both original width
maps. Exchanged and recorded probabilities score full
typed EVA words. No new unit map is assigned to
exchanges. The 112 and 509 fixed cases score zero gain
or residual under both laws. Both additional global
ending and mirrored-gap residuals are also equivalent.
Equal-odds mirrored results repeat the direction in
E2077, positive in ZL and open in IT on this narrower
cohort.

The result is **GLOBAL_BENCHMARK_ACCOUNTS** under the
registered margin, including every single-group deletion.
The tested spelling probabilities use original word roles,
off-fold familiarity and a single interior-run form. The
comparison supplies the full arrangement alternatives,
their shapes, centers, layouts, repeats and stock. It
leaves actual joint generation, page-specific effects in
other observables, physical certainty, language and
meaning open. It falls short of a certified intermediate
breakthrough.

## Verification and closure

Freeze `025d93f5a26500977ce4953f2c2beb9bd9fe6712`.
Producer SHA256 `7cd91788cb223acc2be12284e2ed6a22a4fe348dd64c82b5b89a4d4b6a275a46`.
Independent numerical and structural audit maximum
difference 3.553e−14. Output-only verification rebuilds
the probability, group and fit-separation records.
Producer 8.714 s, auditor 9.294 s, peak below 102 MiB
and 893,023 encoded bytes. Both strict E008 passes
close. The original invented exact-fraction-string
serialization failure and corrected numeric output
are preserved. No raw, image, external, protected
or another source entered.

[Protocol](../experiments/E2078_GLOBAL_SPELLING_EDGE_ORBIT_PROTOCOL.md) |
Closure
