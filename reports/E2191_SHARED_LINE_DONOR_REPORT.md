# E2191. Sharing an earlier donor line changes forecasts only within the margin

## Plain-language summary

We compared reusing separate words from earlier lines with
letting one earlier line guide several word choices.
Both models had exactly the same earlier donor words at each
position, the same spelling model and the same calibrated
reuse strength. Both knew how many words the target line
would contain. Every word and its individual length still
had to be predicted.

Sharing the donor identity made a tiny score gain in ZL
and a tiny loss in IT. Both fell within the fixed comparison
margin, including on the lines where the models could
differ. Joint matches at two positions were also sparse
and within that margin under all three references. This
does not distinguish the tested shared-template mechanism
from independent selection at the calibrated strength.
The exact model and its alignment rule are closed.
A new research question will need a different substantive
prediction or evidence route.

## Complete forecasting evidence

The common reuse strength is .004 or .016 in every original
held rotation. It was selected from a frozen menu on a
separate calibration fold using INDEPENDENT. Q and stock
fit only the other three folds. SHARED and INDEPENDENT have
identical per-position probabilities before any current-line
word is seen. SHARED updates the donor posterior through
the target line. All earlier donors lie on the same literal
page with the same noninitial word count. Recorded line
indices supply ordering and do not certify physical columns.

Equal physical-group bits per complete original word, with
2,000 fixed paired ranges and .02-bit/deletion margin.

| View and cohort | Words / groups | Shared over independent [range] | Shared over fresh [range] |
| --- | ---: | --- | --- |
| ZL full | 5,000 / 43 | +.000146 [−.000038, .000409], equivalent | +.00439 [.00047, .00887], equivalent |
| IT full | 12,676 / 45 | −.000131 [−.000300, .000010], equivalent | +.00427 [.00060, .00860], equivalent |
| ZL active | 1,559 / 23 | +.000674 [−.000140, .001987], equivalent | +.01777 [−.00111, .04242], open |
| IT active | 6,928 / 35 | −.000307 [−.000634, −.000025], equivalent | +.01211 [.00251, .02315], open |
| ZL unfamiliar | 1,452 / 43 | .000000 [.000000, .000000], equivalent | −.00504 [−.00681, −.00352], equivalent |
| IT unfamiliar | 2,877 / 45 | .000000 [.000000, .000000], equivalent | −.00805 [−.00998, −.00611], equivalent |

Primary support passes with 189 responsive ZL lines in
23 groups and 795 IT lines in 35 groups. Familiar full
effects also remain within the margin. The observed
unfamiliar slot increments are identical in the two donor
laws. These comparisons leave little donor-identity
information on that realized unfamiliar cohort. An
equivalent effect at the chosen margin does not identify
the source of the earlier recurrence excess.

## Joint match diagnostic and limits

The two-position statistic averages exact corresponding
matches over every donor and pair of word positions.
It does not pick the best matching donor. Its expected
value is computed exactly from each full law. Equal-group
observed-minus-predicted residuals per thousand responsive
lines are as follows.

| View | Fresh | Independent | Shared |
| --- | ---: | ---: | ---: |
| ZL | +.132 | +.087 | +.064 |
| IT | +.024 | −.034 | −.069 |

Every interval and deletion passes practical equivalence
at the frozen 2-per-thousand margin. The metric is much
smaller than that margin and cannot choose among the laws.
The small calibrated reuse probabilities and this particular
same-count position correspondence delimit the result.
There is no inference about every possible template or
broader copying process. Full earlier-word or target
inventories, future lines and an alternative alignment
were never supplied or selected. No language or meaning,
physical writing sequence or certified intermediate
breakthrough follows.

## Verification and closure

Classify SHARED_INDEPENDENT_EQUIVALENT. Both exact strict
E008 passes consumed and closed. Native phases ran
22.417 and 23.384 seconds with maximum audit delta
1.819 × 10⁻¹², each under 155 MiB.
Independent log-posterior and complete-prefix likelihoods
agree, including the exact finite one-position marginals
and two-position expectation checks. Both complete
invented phases, long posterior stress, independent
group/readback verification and 84 regressions pass.
No protected, outside, image or original raw access,
native failure or repeat.

[Protocol](../experiments/E2191_SHARED_LINE_DONOR_PROTOCOL.md) ·
Closure
