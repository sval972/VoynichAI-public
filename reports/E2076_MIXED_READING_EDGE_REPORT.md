# E2076 — Recorded spelling disagreements have little leverage on the edge gap

## In plain language

We compared lines where the two Voynich transcriptions
agree on word boundaries and both ways of counting
signs. At each word position where the q/y markers
also agree, the calculation allowed either recorded
spelling. It could choose different transcriptions
within the same page and even within repeated
spellings. We kept one way of counting signs at a
time and looked for the smallest and largest possible
advantage for beginning rather than ending changes.

Allowing the spellings to mix lowered the minimum
by just two independent starts across the full roster
of 4,081 positions. The minimum remained positive on
average. For the full roster, one group deletion
lowered the estimate slightly below the preset margin
of two starts per hundred positions. The joint result
therefore stays open. On pages with differing
spellings, the minimum stayed above that margin
under every one-group deletion. No retained page
with a strictly positive whole-witness minimum could
be turned negative by the admitted mixtures.

## Frozen evidence

There are 493 whole original lines on 57 literal
pages and 35 physical groups. The original E2070
geometry gives 4,089 slots with 111 typed disagreements.
Eight differences change the q/y markers, leaving
4,081 eligible positions and 103 disagreements.
All 57 pages have exact bounds. The conservative
oversized-component fallback is unused.

The ending root count minus the beginning root count
is the beginning advantage. Units are starts per
100 original retained positions with equal physical
group weights. Ranges resample physical groups.

| Scope and endpoint | Pooled numerator | Advantage [range] | Single deletions | Margin decision |
| --- | ---: | ---: | ---: | --- |
| All, whole-reading minimum | 200 | +2.286 [+0.344, +4.210] | [2.007, 2.721] | POSITIVE |
| All, mixed minimum | 198 | +2.262 [+0.320, +4.179] | [1.983, 2.697] | OPEN |
| All, mixed maximum | 289 | +5.190 [+2.940, +7.512] | [4.723, 5.652] | POSITIVE |
| Differing pages, whole-reading minimum | 192 | +3.259 [+1.172, +5.397] | [2.979, 3.782] | POSITIVE |
| Differing pages, mixed minimum | 190 | +3.228 [+1.123, +5.366] | [2.947, 3.750] | POSITIVE |
| Differing pages, mixed maximum | 270 | +6.096 [+3.785, +8.440] | [5.521, 6.728] | POSITIVE |

The differing-pages panel holds 3,462 positions on 43
pages and 27 groups. Exact mixed maxima are only one
root higher than whole-reading maxima in the pooled
counts. The main decision is **OPEN**. The marginal
threshold crossing is smaller than either sampling
range. Both exact extrema describe the artificial
domain of using two recorded alternatives. The test
cannot include an omitted line, an unrecorded spelling,
a common transcription error, or another way to
segment the manuscript. These correlated TRAIN views
provide no historical identification, translation or
certified intermediate breakthrough.

The next study will check whether the beginning
advantage reflects which edge fragments occur on the
page or how those fragments attach to the rest of a
word.

## Verification and closure

Freeze `3841ff8f7872821338f2032b92bb51230c7bda24`. Byte-identical
actual output SHA256 `9bef3255496c1f348e864f77ebcbc2f72d88c873670463232f05ebd37df60a81`.
Producer 1.443 s, auditor 1.581 s, below 102 MiB,
49,277 encoded bytes. The independent audit verifies
all grouping and component extrema; the output-only
check reconstructs raw counts and group decisions.
The first invented counterexample calculation was
wrong and is preserved next to the corrected case
and exhaustive checks. Both exact strict TRAIN passes
close. No raw, image, external or protected records
were opened.

[Protocol](../experiments/E2076_MIXED_READING_EDGE_PROTOCOL.md) |
Closure
