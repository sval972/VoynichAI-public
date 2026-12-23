# E2034 — Actual page vocabulary brings replacement counts close

## In plain language

Earlier work found more related spellings on separate lines than
a model predicted. We asked whether the difference comes from
which spellings appear on a page or how those spellings are
distributed across its lines. We gave the new comparison the
actual inventory for each line role and both word widths, then
calculated the count expected from random placement within
those constraints. All four expected rates came close to the
observed rates. There is uncertainty about whether placement
makes a smaller difference. Next forecast spellings from donor
lines without supplying the actual target words.

## Results

The native study reproduces all original full E2029 geometry.
ZL has 30,633 different-line, different-role pairs across 30
physical groups. IT has 220,169 across 42. The width-conditioned
reference has 2,985 and 4,342 mobile pairs in 25 and 26 groups
in ZL, and 32,108 and 43,915 in 39 and 40 groups in IT. All
four coverage gates pass. The rates weight groups equally.

| Transcription and units | Observed | E2029 fitted baseline | Exact role stock | Exact role and width stock | Residual after role and width [95% range] |
|---|---:|---:|---:|---:|---:|
| ZL typed | 30.47 | 15.71 | 31.47 | 30.46 | +0.005 [−1.39,+1.62] |
| ZL canonical | 40.78 | 23.87 | 40.05 | 39.21 | +1.58 [−1.61,+5.86] |
| IT typed | 31.41 | 15.89 | 31.76 | 31.31 | +0.11 [−0.85,+1.16] |
| IT canonical | 46.60 | 24.01 | 46.46 | 46.23 | +0.37 [−0.60,+1.44] |

These are events per thousand eligible cross-line pairs. The
role-only residuals and the width-reference changes remain open
in all four comparisons. None of the primary intervals satisfies
the one-per-thousand equivalence rule. All span zero. The
frozen joint outcome is **OPEN**.

With the role and width inventory supplied, the observed and
expected same-line events are 107/109.63 and 148/157.38 for ZL,
and 309/326.37 and 461/480.99 for IT. Same-line and cross-line
count residuals are exact opposites at each page parity. The
expected rates explain most of the numerical discrepancy with
the earlier fitted baseline at the point estimates. The input
includes the observed spellings, which leaves their origin and
distribution to a separate prediction test.

## Verification and scope

The two archives are byte-identical at
`7a92148e4342ad874989cc4b1cfa4e977d63998cd7e9ba4a86eada8dae35dd4a` under freeze
`66271db22306f660ccffc92f97973ef93c2a821a`. The output-only
audit reconstructs each finer role/width cell, the marginal
totals, independent probabilities, deletion ranges and all
seeded resamples. Producer time was 14.77 s. The 263.52 s audit
exceeded the three-minute estimate and stayed below the six-minute
cap. Both used under 122 MiB. Two strict E008 TRAIN passes
consumed and closed. No source was reopened to verify the outputs.
No protected data, historical writing or manuscript image entered.

[Protocol](../experiments/E2034_REPLACEMENT_INVENTORY_PROTOCOL.md) |
Closure
