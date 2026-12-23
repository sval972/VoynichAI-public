# E2015 — Custom widths rescue most linked runs, with exact exceptions

## In plain language

We asked whether carrying an entire word onto the next
line could create the recorded breaks. Every completed
line has to fit. Adding the next line's first word to
the preceding line has to exceed the limit. We gave each
linked run its own choice of line limit and sign widths.
We checked every inequality on both ways of counting
transcribed signs.

Most runs can satisfy those conditions. Two runs in a
single IT physical group fail in both counting systems,
even after choosing the widths most favorable to wrapping.
These are genuine counterexamples to applying the exact
rule to every run. They do not meet the prespecified
spread criterion for a recurrent problem. Next test whether
the separate solutions can use shared sign widths within
a physical group while still allowing different line limits
for different runs.

## Frozen results

| Witness | Links / physical groups | Runs | Impossible, typed | Impossible, canonical | Impossible in both | Feasible in both |
|---|---:|---:|---:|---:|---:|---:|
| ZL EVA | 226 / 35 | 151 | 1 | 0 | 0 | 150 |
| IT EVA | 1,213 / 43 | 310 | 3 | 2 | 2 | 307 |

In the fixed unit-width and zero-gap benchmark, 23 ZL and
130 IT typed runs fail. The corresponding canonical counts
are 28 and 180. The two robust-to-representation IT failures
contain 16 and 25 lines. The equal-group prevalence in IT
is .01163, with [.00000,.03488] as the group interval and
[.00000,.01190] as the group deletion range. ZL is zero in
the joint count. The verdict remains OPEN at the .05
recurrence threshold. Both exact support gates pass. Keep
the two mixed-representation cases in their original panels.

These rates reveal the flexibility of a different additive
metric per run. Evidence of compatibility is not a forecast.
The layouts and word positions are supplied, and no glyph
dimensions, spacing decisions or physical column capacities
were observed. Variable ink widths, intended line endings,
shorthand and other processes remain possible. The two
transcriptions are dependent records of one manuscript.
No language evidence or independently confirmed breakthrough.

## Verification

The two formulations give byte-identical analytic results
at `7206252f65eaf8cfa94ccf548173213f7896fe8b5daefd0e0ca839f08c0d63fa`.
Output-only checks reconstructed every chain edge and
result, and validated 922 separate exact certificates
per phase against the new integer geometry. Each
certificate proves either a feasible strict gap or a
componentwise contradiction to all permitted widths.
The two phases took 29.50 and 31.28 seconds with peaks
below 100 MiB. E008 and both E1108 link ledgers consumed
one producer and one auditor pass each. All exact passes
close at `c6ba880d30b520d12e7bcfb05aed24a870d9ebe1`. No native retries,
old body replays, raw material, protected data, images or
outside source were used. The source-free pinned solver
could not be read under current permissions. The standard
runtime calculation passed 100 independent finite controls,
planted cases, complete invented dispatch and 60 regressions.

[Protocol](../experiments/E2015_ADDITIVE_WRAP_PROTOCOL.md) |
Closure
