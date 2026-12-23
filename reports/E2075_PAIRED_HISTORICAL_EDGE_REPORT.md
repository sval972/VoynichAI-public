# E2075 — Known fixed-width expansions make a small change to the edge gap

## In plain language

A known medieval edition records both the written form
and the expanded reading of marked words. We used only
word occurrences whose lengths stayed the same, while
retaining the exclusions. We asked how many unrelated
forms would have to be introduced if all others could
come from changing either the beginning or end of an
already available form. The same aligned forms count
before and after the intervention.

Individual relationships changed on 119 of 123 pages.
Beginnings gained about two-thirds of one start per
hundred forms relative to endings. The shift stayed
inside the preset margin of two per hundred. Keeping
only one-to-one written and expanded forms gave the
same decision. This particular intervention makes a
small difference beside the three-to-six-point Voynich
gap. It leaves other writing conventions and excluded
width changes open. Next test the manuscript gap across
alternative spellings actually recorded by its witnesses.

## Frozen comparison

We retained the original 59,158 accepted and 4,068
excluded records. The 21,275 documented changes divide
into 15,375 with different widths and 5,900 with the
same width. Of the latter, 5,042 have width at least
three. The full eligible frame holds 33,547 occurrences
including unchanged ones, 26,831 distinct literal
written–expanded signatures by page, and 3,622
different endpoint signatures. The separate one-to-one
frame holds 26,599 distinct signatures, 3,505 changed.

Positive scores mean beginning changes require fewer
starts than ending changes. The change column is the
expanded gap minus the written gap. Units are starts
per 100 shared signatures, with equal page weights
and 2,000 fixed paired resamples.

| Scope | Written gap [range] | Expanded gap [range] | Change [range] | Change decision |
| --- | ---: | ---: | ---: | --- |
| All aligned types | −0.240 [−0.904, +0.382] | +0.429 [−0.220, +1.040] | +0.669 [+0.602, +0.742] | EQUIVALENT |
| One-to-one paired types | +0.022 [−0.589, +0.628] | +0.519 [−0.087, +1.124] | +0.498 [+0.430, +0.562] | EQUIVALENT |

Both effects are positive in sign and stay well
within the two-point practical equivalence band.
Neither absolute gap passes a directional margin.
In the full cohort, the archived change creates 709
and removes 159 beginning contacts. It creates 14
and removes 1 ending contact. An exact positionwise
bijective symbol relabeling would preserve every
contact. Root counts and contact summaries capture
different consequences of the annotated changes.

The measure uses original edition codepoints and
equal-width aligned vertices. The Voynich test uses
a different corpus, two unit maps and q/y matching.
This comparison calibrates one known writing practice
at the chosen scale. It establishes no language,
meaning or intermediate breakthrough for Voynich.

## Verification and closure

Freeze `b9ca4ee62f4b436a2497d11751525e939a169b40`. Both archives
share SHA256 `aa1b54a402de23951afb1ac9924de4524f386e56dfe5e5ce80aae3747f7e6aeb`.
Output-only checks recover all counts, group estimates
and exact proof digests. The independent explicit
paired-type audit agrees exactly with the class tally.
Producer 2.274 s, auditor 20.892 s, peak below 239 MiB,
190,412 encoded bytes. Both exact E013 passes close.
The width census independently agrees with the earlier
producer-only E2069 checkpoint. Its order-cost failure
remains closed, without retrospective estimates or
a rerun. No Voynich source, raw edition, protected
data, images or external material entered.

[Protocol](../experiments/E2075_PAIRED_HISTORICAL_EDGE_PROTOCOL.md) |
Closure
