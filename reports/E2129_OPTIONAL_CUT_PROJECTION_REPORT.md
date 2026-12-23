# E2129 — Ordinary cut scores do not reliably predict the other transcription's optional choices

## In plain language

On some lines ZL gives two possible spacing
readings. We took lines where both transcriptions
give exactly the same signs and agree on the cuts
shared by both ZL readings. The IT transcription
can then keep or omit each optional ZL space.
We gave every predictor the same number of kept
spaces in each manuscript group and asked which
positions IT actually chose.

Using the individual signs around a space did
not reliably beat giving all allowed choices
equal odds. Adding the sign-pair information also
left the result open. The pairing cue on its own
was worse than equal odds. The simple cues that
helped predict ordinary cuts therefore provide
no supported prediction of these optional
choices on the matched lines. The test concerns
agreement between transcriptions and does not
decide whether the original manuscript has a gap.

Next we test an exact direction question inside
words where reversing a sign path keeps its
inventory and undirected adjacency counts.

## Frozen assessment

**OPEN_OR_MIXED.** Out of 529 affected ZL loci,
300 are exact eligible same-tape nested IT
correspondences. Seven have no IT counterpart.
Another 169 have different tapes, 11 lack a
shared cut and 42 have an IT cut outside the
candidate set. All earlier unchanged cases and
five split-only loci remain in the census.

ALL has 432 optional sites in 38 represented
groups. The 27 informative groups have 416 sites,
with 261 kept and 155 omitted. INTERNAL has 215
sites in 32 represented groups. Its 21 informative
groups have 199 sites, with 115 kept and 84 omitted.
Both support gates pass. Degenerate whole-group
assignments have exact zero log score under every
law and never contribute an informative group.

| Contrast in bits per optional site | ALL [paired range] | INTERNAL [paired range] |
| --- | ---: | ---: |
| FULL_OVER_EDGES | 0.02003 [-0.08121, 0.12908] OPEN | 0.01421 [-0.15851, 0.19037] OPEN |
| FULL_OVER_FAIR | -0.08484 [-0.23538, 0.07205] OPEN | -0.05368 [-0.33754, 0.17633] OPEN |
| EDGES_OVER_FAIR | -0.10487 [-0.27745, 0.05928] OPEN | -0.06789 [-0.31344, 0.15423] OPEN |
| STOP_OVER_FAIR | -0.01681 [-0.17794, 0.14584] OPEN | -0.06420 [-0.29568, 0.13420] OPEN |
| ONSET_OVER_FAIR | -0.14940 [-0.33393, 0.00035] OPEN | -0.05407 [-0.24958, 0.10366] OPEN |
| PAIR_OVER_FAIR | -0.29284 [-0.41340, -0.18126] NEGATIVE | -0.15552 [-0.28819, -0.02653] NEGATIVE |

FULL over EDGES is +.02003 on ALL with
deletions [−.00796, .03847]. Its paired range
crosses zero. The point and the deletions do
not jointly support the .02 criterion. Neither
FULL nor EDGES beats FAIR. On both panels, PAIR
alone loses to FAIR. Qualify all statements by
the fixed physical-group count, the same-tape
scope and correlated transcriptions. The models
were fit only to the other ZL strict groups.
Group resampling holds those fits fixed.
No physical spacing truth, language evidence
or certified intermediate breakthrough.

## Verification and closure

Independent exact selected- and omitted-subset
normalizers agree with direct finite masks and
the fixed FAIR calculation. Both current data
phases independently reproduce the scope, fit
exclusion, candidate and target totals and
group effects. Maximum native difference
2.842e−14, producer 3.878 s, auditor 3.648 s,
32,300 encoded bytes. Both invented paths and
84 regressions pass. The original inherited
invented-only assertion failure remains paired
with its successful corrected run. Both exact
E008 TRAIN passes close. No protected, raw
or image source use.

[Protocol](../experiments/E2129_OPTIONAL_CUT_PROJECTION_PROTOCOL.md) |
Closure
