# E2016 — Sharing additive widths across individually feasible runs

## Sole input and analysis frame

Use the E2015 verified numeric result, results/E2015/producer.json.gz,
SHA256 7206252f65eaf8cfa94ccf548173213f7896fe8b5daefd0e0ca839f08c0d63fa.
One new numeric producer and one numeric auditor pass. The
literal hash history returned UNKNOWN_IN_INDEX_COVERAGE.
Reconcile E2015's completed result, E008/E1108/1930 derived
provenance and all previously closed passes. The E2015
geometry contains sign-count vectors and line identities.
No ordered word or sign sequence, E008/E1108 source pass,
prior proof-file read, image, protected, raw or outside input.

Keep separate witness and unit-representation panels. Each
physical group contributes exactly those complete E2015
recorded runs for which both unit representations allow a
strict common overflow gap with independent widths and
capacity per run. A group is eligible if it contains two
or more such runs. The four already flagged runs cannot create
the new contradiction. Keep the excluded groups and run
counts in the coverage ledger. Within each representation
explicitly align count vectors by symbol labels, including
the archived gap column. Do not change chain boundaries,
line roles, glyph mappings or held group identities.

## Competing width models and verdict

Use one nonnegative width vector w across each eligible group,
with sum at most one, and a separate nonnegative capacity C_r
for every retained run r. Require max_j A_rj*w at most C_r
and min_i B_ri*w at least C_r+t for a common t>0. An independent
run metric already satisfies each system separately. The shared
metric may fail even with separate capacities. A zero margin
rejects a shared vector for that group. A positive margin
shows feasibility at the supplied counts. It does not predict
line breaks or establish physical sign widths.

Require 60 retained runs in at least 20 eligible physical
groups per witness. Gate each witness separately. The primary
event is impossibility in both representations on an eligible
group's same roster. Equal physical-group weights. Quantify
the interval and all deletions with 2,000 fixed resamples at
seeds 2016000 and 2016100. Recurrent incompatibility requires
the point and all deletions above .10 and the lower group
endpoint above zero. Report per-view one or both repeated
exclusions, zero joint, OPEN or UNASSESSABLE. Preserve exact
counterexamples below the recurrence threshold. Report
each unit panel separately as a diagnostic. This is a
necessary condition of additive width consistency at the
group scope. Separate-capacity changes already allowed
cannot explain a contradiction. Running sign shape, spacing
variation, transcription, automatically carried words,
and intentional cuts remain possibilities.

## Exact control and proof

Producer eliminates capacity. Across each run require
(B_ri-A_rj)*w at least t. Start with each run's worst pair
at uniform positive widths and add its current worst violating
pair after each solve. Stop on a certified optimum of zero
or strict feasibility on every original constraint. Auditor
keeps the separate capacity variables and solves all original
fit and overflow rows with duplicate count rows consolidated.
Both use E2015's exact pivot routine. A primal proof is a
rational width vector and positive margin on every run. For
infeasibility, keep convex weights on fits and overflows,
with the fit and overflow weight totals equal separately
in each run. Across the group the weighted fit vector must
weakly dominate the weighted overflow vector componentwise,
with total overflow weight one. Verify both phases against
the new integer output, without opening the input again.

Qualify tied, feasible, incompatible and misleading panels.
Complete two invented passes with many groups, both proof
types and a long/repeated constraint case. CPU cap 600 seconds,
512 MiB, 4 MiB decoded result, 4 MiB per proof file and 1 MiB
of group checkpoints. Cap exact pivot and constraint-generation
iterations. Preserve original failures. No native retry or
backfill, with unused authorized phases retired on failure.
