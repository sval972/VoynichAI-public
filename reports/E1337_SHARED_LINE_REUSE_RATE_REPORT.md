_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1337 — A line-shared reuse rate and slot-by-slot redraw score nearly the same

4 November 2026. Cycle 53 block 2. Freeze `035f4687a9`.
Outcome `WITHIN_RATE_LIFETIME_MARGIN`. Independent `AUDIT_PASS`.

## Plain-language account

Earlier same-length words helped predict complete spellings. We asked
whether each line has a persistent tendency to reuse words. One model
draws a low or high reuse rate at the start of a line and keeps it.
The other draws from the same two rates for each target word. The
rates are zero and 1/64, equally likely, so both start with an
average rate of 1/128 and use the same pool of earlier words.

The two predictions were practically equivalent at the preset margin
in both transcriptions. The shared rate scored about .0005 bits per
line lower on average, and both rules gained about .097 bits per
line over no reuse. This constrains the tested low-rate spread.
Other forms or strengths of clustering remain open.

The fixed rates also limit how much of the observed adjacent-repeat
gap these rules can explain. Even if every reuse draw selected the
adjacent word, the higher rate could add at most 13.70 ZL or 14.11 IT
expected adjacent repeats on the E1334 histories. The original gaps
were 25.42 and 24.37. Better full-spelling prediction therefore
coexists with a remaining repeat deficit under this upper bound.

Next screen whether the fixed-rate reuse gain occurs in an already
audited historical text when length and donor opportunities are
comparable. That would assess specificity before introducing more
rates or donor rules. No historical operation, reading or intermediate
breakthrough is established here.

## Frozen results

Effects are bits per visible line, equally weighted across physical groups.

| Contrast | ZL mean and 95% range | IT mean and 95% range |
| --- | ---: | ---: |
| Shared minus redraw | −.000545 [−.001970, .000657] | −.000494 [−.001895, .000711] |
| Shared minus base | .096331 [.029981, .186725] | .096938 [.031138, .182913] |
| Redraw minus base | .096876 [.030175, .188065] | .097432 [.031228, .184024] |

Both primary ranges fit within ±.02. The pooled shared-minus-redraw
values were .000085 and .000164. Eighteen groups in each witness favored
redraw. The support gate passed on 518/521 lines across 41 groups per
witness with at least two eligible opportunities. All 679 lines and
43 groups remain in the score, with 2,172/2,242 eligible slots.

The descriptive upper bound uses the E1334 same-length adjacent
opportunities, 877 and 903. At every observed prefix the shared
posterior reuse rate is bounded by 1/64, and the independent rate
is 1/128. At unequal lengths the repeat probability remains zero.
This is a bound on forecasts under the fixed supplied histories.

## Verification and closure

Direct line mixtures and independent sequential posterior calculations
agreed. REDRAW reproduced the exact E1336 POOL gain per group. Sixty-three
source-free checks passed. Producer and audit took 30.59 and 24.62 seconds.
Compressed aggregate packets occupy 566,623 bytes.

All twelve exact derived TRAIN passes are closed. No fit, original
annotation source, raw or protected material, image or external source
The secondary window was unavailable.
