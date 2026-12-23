# E2169. An earlier cue does not resolve exact donor choice

## In plain language

We compared which earlier spelling a model should reuse.
One selected the latest word of the required shape.
Another searched earlier lines for a word preceded by
the same kind of word as the current cue. A third used
a different cue at a comparable distance. All used the
same copy probability and background spelling law.

ZL offered enough words to compare distinct choices.
They came from 15 physical groups, short of the required
18. The IT comparison passed support and stayed open.
The cue pointed toward some words that the other models
predicted too rarely. Using it as the copy rule did not
clearly improve the complete forecast. In the full word
sets the score differences were small.

We will next check an earlier observation with stronger
support. Exact spelling returns after one different shape
more often than the reset law expects. The next test asks
whether any allowed whole-line reading can remove it.

## Frozen score results

**UNASSESSABLE_DIVERGENT** jointly. The sources supply
4,318/11,101 possible current cues. There are 2,334/8,012
eligible earlier-line donor cases and 391/2,299 choices
where the cue donor is older than same-pool recency.
The DIVERGENT studies have 287/1,867 targets in 15/30
physical groups. Every one has positive learned copy
weight. The ZL target count passes but its group count
falls short. All calibration gates pass with the original
three-fit, one-calibration, one-held split.

Effects are bits per complete word, equal-group weighting,
paired 2,000 group ranges, .02 margin and all deletions.
Only the primary subset selection uses the actual target
shape, after complete forecasts have been formed.

| Witness and scope | Words / groups | Cue − index | Cue − recent | Cue − age control |
| --- | ---: | --- | --- | --- |
| ZL FULL | 5,000 / 43 | -0.00409 [-0.01303, 0.00252] EQUIVALENT | -0.00060 [-0.00259, 0.00136] EQUIVALENT | -0.00170 [-0.00392, 0.00054] EQUIVALENT |
| ZL UNFAMILIAR | 1,452 / 43 | -0.01144 [-0.02814, -0.00054] OPEN | 0.00000 [0.00000, 0.00000] EQUIVALENT | -0.00283 [-0.00745, 0.00000] EQUIVALENT |
| ZL DIVERGENT | 287 / 15 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE |
| IT FULL | 12,676 / 45 | -0.00550 [-0.01132, 0.00021] EQUIVALENT | 0.00074 [-0.00165, 0.00305] EQUIVALENT | -0.00015 [-0.00203, 0.00166] EQUIVALENT |
| IT UNFAMILIAR | 2,877 / 45 | -0.00443 [-0.01668, 0.00353] EQUIVALENT | 0.00219 [-0.00039, 0.00553] EQUIVALENT | 0.00166 [0.00000, 0.00410] EQUIVALENT |
| IT DIVERGENT | 1,867 / 30 | -0.06159 [-0.19822, 0.02590] OPEN | 0.00477 [-0.07610, 0.07182] OPEN | -0.01854 [-0.07209, 0.03292] OPEN |

## Exact event diagnostics

The event roster supplies actual shape and the causal
selected choices. Numbers are rates in percent. Status
compares actual minus expected against the frozen .02
probability margin. RECENT and AGE can choose the same
spelling; the union counts each observed word once.
All four ZL rate gates miss the physical-group requirement.

| Witness and event | Hits | Actual % | INDEX predicted | RECENT predicted | CUE predicted | AGE predicted |
| --- | ---: | ---: | --- | --- | --- | --- |
| ZL CUE_TOKEN | 29 | 8.543 | 4.978 UNASSESSABLE | 4.784 UNASSESSABLE | 14.388 UNASSESSABLE | 4.784 UNASSESSABLE |
| ZL RECENT_TOKEN | 36 | 10.523 | 11.979 UNASSESSABLE | 15.609 UNASSESSABLE | 6.005 UNASSESSABLE | 11.511 UNASSESSABLE |
| ZL AGE_TOKEN | 39 | 12.151 | 10.067 UNASSESSABLE | 11.704 UNASSESSABLE | 6.198 UNASSESSABLE | 15.801 UNASSESSABLE |
| ZL ANY_DONOR | 79 | 23.544 | 19.184 UNASSESSABLE | 22.488 UNASSESSABLE | 22.488 UNASSESSABLE | 22.488 UNASSESSABLE |
| IT CUE_TOKEN | 181 | 9.560 | 4.528 POSITIVE | 4.186 POSITIVE | 12.769 OPEN | 4.186 POSITIVE |
| IT RECENT_TOKEN | 165 | 6.537 | 10.047 OPEN | 12.733 NEGATIVE | 4.149 OPEN | 9.197 OPEN |
| IT AGE_TOKEN | 159 | 8.145 | 8.054 OPEN | 9.737 OPEN | 4.689 POSITIVE | 13.273 NEGATIVE |
| IT ANY_DONOR | 392 | 20.233 | 16.565 OPEN | 18.868 OPEN | 18.868 OPEN | 18.868 OPEN |

IT CUE_TOKEN has positive shortfalls under INDEX, RECENT,
and AGE, and an open CUE residual. CUE also underpredicts
the AGE_TOKEN outcome. Its three proper-score comparisons
on the common divergent roster are open. The observed cue
is a shape similarity under the supplied line and role
history. It gives no evidence of lexical meaning or an
identified production mechanism. Fixed-fit uncertainty
omits selection on these related TRAIN views.

## Verification and closure

Freeze `6d52c1276fd122a633fe7d09b713c70bc7ee5557`, producer SHA256
`03f43a653d2d01c0c8b0d9d553c73c7612956ac9719f5468962c4fa22291d30d`.
Maximum discrepancy 1.8190e-12.
Independently reconstructed donor order and age, all
design censuses and exact rate unions, physical-group
ledger and deletions. Producer 19.357 s, auditor
20.360 s, both below 153 MiB, 352,501 decoded bytes.
Both precise strict TRAIN phases are consumed and closed.
No other source access. No certified intermediate breakthrough.

[Protocol](../experiments/E2169_CAUSAL_CUE_RECALL_PROTOCOL.md) |
Closure
