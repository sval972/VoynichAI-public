# E1383 — The recombination gap shrinks on shared lines

Cycle 62 block 3. `UNRESOLVED`. Independent audit passed.

## Plain-language account

The earlier test found that one transcription had a clearer excess of same-line
word pairs that differ by one character and were never seen together during
fitting. We asked whether the gap would persist if the two transcriptions were
compared on exactly the same manuscript lines. We first matched the lines
being scored, then also matched the fitting lines. Each transcription kept
its own words and its own record of which pairs had previously occurred.

The estimated gap fell from 9.81 to 4.15 per 1,000 opportunities. Its range
still included both zero and a difference larger than five. Both changes in
coverage contributed to the smaller point estimate, and the test remains
inconclusive about how much the transcriptions differ on the same lines.
This limits what we can infer about novel pairs. A next comparison should
test the stronger overall one-character clustering signal across actual
line boundaries, where a line-specific mechanism and a process that carries
across lines can differ.

## Frozen comparison

The two strict TRAIN frames had 679 exact common loci in 43 paired physical
groups. The common panel offered 3,472 ZL and 3,609 IT equal-length tail-slot
pairs. Positive recombined expectations in 37 ZL and 38 IT groups passed the
joint support gates. Effects are equal-group excesses per 1,000 opportunities.
Brackets give the frozen group bootstrap ranges. Original point estimates were
reproduced from the full ledgers and checked against E1382's receipt.

| Population | ZL | IT | IT minus ZL |
| --- | ---: | ---: | ---: |
| Original | -1.323298 | +8.487580 | +9.810877 |
| Matched evaluation, full fit | -0.039834 [-8.918283, 9.264185] | +7.062703 [-2.113258, 17.593076] | +7.102536 [-2.179106, 17.637747] |
| Matched evaluation and fit | +0.189799 [-8.803553, 9.505630] | +4.336818 [-4.124438, 13.033244] | +4.147019 [-0.151757, 8.701320] |

Matching the evaluation population changed the point gap by -2.708341 and
matching the fit changed it by a further -2.955517. Exact rational accounting
is retained. The evaluation change combines line selection, group selection
and a new reference pool, so the partition describes these particular panel
changes. The transcriptions can offer different word pairs on the same line.
The result supplies neither an independent replication nor a causal estimate
of transcription differences. It falls short of an intermediate breakthrough.

## Verification and closure

The producer intersected identity maps and the auditor independently matched
sorted identities. They used separate E1382 counting paths for fit histories
and group expectations, plus separate bootstrap implementations. The auditor
matched the exact ledgers and decisions. Four SHA-bound TRAIN passes are closed
under freeze `2b811c6f22`. Results retain locus and source identities and
numeric counts. E1382's original verdict is unchanged.
