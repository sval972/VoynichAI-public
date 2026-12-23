# E1864 - Can a preceding complete word explain a fused ending?

## Question and input

E1859 favors an independently sampled familiar-piece forecast. E1840
rules out a majority explanation using a different earlier-donor rule
that changes at most two terminal signs. E1862 adds a symmetric local
edit dependence and misses the joint rule. Here test a directional
prediction that those studies do not use. A complete word already
recorded earlier in the line may become an intact outer piece of its
ending. A local immediate donor should favor the last preceding body
word over a bag of all earlier body words. A more diffuse line stock
should help without an immediate preference. An independent fusion
mechanism should gain little from either anchor.

Park a new physical inverse until reliable known boundary truth is
available. Park an unconstrained page dependence model because it does
not separate these within-line predictions. The width study is separate.
All decisions here concern eligible TRAIN.

Exact E008 SHA history check misses bounded coverage. Reconciled
with E008, E1840, E1859 and E1862. One new exact derived TRAIN pass per
phase. No reuse of closed result payload, protected data, raw text,
images, historical or outside input. Preserve source identities, both
strict witnesses, the same noninitial slots and full-fold novelty vetoes.

## Fixed comparison

All models receive the final width and ordered noninitial preceding
words from the same line, excluding its opening and final word. The
scoring event is the complete final word. BASE and IID FUSE are from
E1859, ignoring the supplied history. LAST FUSE and BAG FUSE use the
same BASE and the same two- or three-piece fusion branch. The only
difference is how the branch chooses one entire outer component from
the observed history. LAST uses the last recorded body word. BAG
gives each preceding body occurrence equal prior weight. In both,
choose the left or right edge with equal prior odds and generate
the rest from the complete independent fitting stock. Condition the
draw jointly on total width, retaining multiplicities. Use the same
E1859 piece-count support and equal odds. If a supported piece count
has zero feasible anchor mass, keep its original IID piece law.
If no fusion count has support, use BASE. Unseen signs in a history
word exclude that occurrence as an anchor. A rejected last donor
does not move LAST to another position. No first word is exposed.

Fit each one-parameter mixture by E1859's grid and nested equal-group
complete final log score. Each model has one fitted parameter and
identical training data and observed information. No held group or
novelty label enters fitting. Score every final and separate novel
finals. Require 25 groups and 200 novel finals per witness, with at
least 100 novel finals per witness for which the last donor is
eligible by width and alphabet at one or more supported piece counts.

## Decision and diagnostics

An immediate donor result requires LAST FUSE to beat IID FUSE and
BAG FUSE by .025 bits per novel final in the equal-group full point
and all single-group deletions, with positive lower endpoints from
2,000 group resamples. A diffuse donor result requires BAG FUSE to
beat both competitors by the same rule. Report both against BASE,
and require no loss below -.025 versus IID FUSE in the all-final
equal-group full point for either declared result. Disagreement or
missing support remains open or unassessable. Seeds 1864000 plus
100 times witness index plus score panel and contrast offsets in code.

Generate 19 cohorts of final words only at the supplied histories and
widths. Report the novel-final rate and the rates of an exact proper
outer piece matching the last body word or any body word. Rates use
equal group means and exclude donor signs unknown to the fit. Require
the declared winning law to meet all three generation screens in both
views. Screens use E1859's .05 tolerance for novelty and .03 for
both donor rates, plus the simulated extremes. These are conditional
checks. Do not interpret an outer substring as an actual original word
or claim that the model generates complete lines.

Exhaustively verify anchored scores by independent small-stock
enumeration, including duplicate donors, both sides, unavailable
anchors, and changed ordering at fixed inventory. Verify sampler,
fold isolation and both full-size invented phases. Local CPU expected
under two minutes per phase, hard 300 seconds, 512 MiB and 16 MiB
output. Checkpoint each fold and cohort. No native retry.
