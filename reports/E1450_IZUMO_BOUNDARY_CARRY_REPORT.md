# The published shelf underpredicts q after y outside its fit

4 November 2026. Cycle 76 block 1. E1450 frozen at `0d75a8f0aa`.
UNRESOLVED, AUDIT_PASS.

## Plain-language account

Izumo's published generator carries the previous word's last
sign into the compartment used to start the next word. We
compared that exact rule with resetting the same stock to its
neutral compartment. We tested the next word's first sign for
`q` on training folios outside the generator's known fit.

The carried stock predicts `q` after `y` about 8.7% of the
time. The transcriptions show about 32% in ZL and 29% in IT.
Some other endings have no `q` in their next-word compartments,
yet 129 such openings are recorded across the two witnesses.
The overall score comparison did not reliably favor carry or
reset in both witnesses. These findings identify precise limits
of the published stock on this sample.

## Observations

The neutral compartment predicts `q` with probability 1/7.
The carried compartment after `y` predicts 2/23. The table
reports pooled observed and predicted q rates on supported
boundaries. The other-ending forecast averages the fixed
carry probabilities over those observed terminal units.

| Witness | After-y boundaries | q observed | q forecast | Other boundaries | q observed | q forecast | Zero-probability observed q |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL | 2,220 | 32.39% | 8.70% | 2,653 | 8.18% | 5.14% | 44 |
| IT | 5,101 | 29.45% | 8.70% | 6,557 | 7.35% | 5.10% | 85 |

ZL supports 4,873 of 4,917 parsed boundaries in 42 groups.
IT supports 11,658 of 11,766 in 44 groups. Unrepresented
carry addresses excluded 44 and 108 opportunities. The
exact identities and terminal-unit counts are retained.
Each witness excluded three lines in the known external fit
group f2. Local protected f7 stayed closed. Whole-line parser
exclusions numbered 9 ZL and 105 IT. Both support gates passed.

The score is reference squared error minus carry squared error.
Positive favors carry. Estimates are equal-group means with
paired 95% intervals.

| Reference | ZL | IT |
|---|---:|---:|
| Reset | −.00543 [−.00921, −.00154] | −.00160 [−.00458, .00138] |
| Off-fold mean carry probability | .00064 [−.00063, .00193] | .00114 [.00038, .00197] |
| Off-fold empirical by terminal unit | −.00700 [−.01856, .00445] | −.00326 [−.01064, .00445] |

The audit independently reconstructed the reachable kernel's
age-zero q masses and all 16,531 supported scores. Zero-mass
cases remained in scoring. The two transcriptions represent
one manuscript and the 129 cases are witness observations,
not a count of distinct manuscript loci. The audit archive
used 1,517,915 uncompressed bytes. Six derived passes closed.

## Inference and next decision

The fixed carry law captures the direction of the pooled
after-y contrast, with much less separation than observed.
It also forbids some recorded openings even at represented
addresses. Neither frozen score criterion passes jointly.
This constrains the published inventory under the supplied
transcription and parser. It does not identify the historical
process or exclude other shelf constructions. The result
falls short of an intermediate breakthrough.

Close the exact binary forecast. Next screen a full initial-unit
test. Compare the stock's weighted distribution with uniform
weights over its exact allowed outputs and an off-fold empirical
benchmark. Preserve forbidden observations separately from
miscalibration among allowed outputs. That comparison can
distinguish gaps in the stock's available outputs from the way
it weights them, without tuning the published stock.
