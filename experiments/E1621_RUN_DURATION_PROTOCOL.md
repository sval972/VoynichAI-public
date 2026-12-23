_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1621 — Can a fixed continuation probability produce the recorded runs?

## Observable and mechanism

Use the exact E008 derived TRAIN conversion once per phase. Its
checksum history miss was reconciled through E008, E1588 and
E1613–20. Use strict EVA separately and the 441 common loci
with identical complete retained tails. Keep the latter a single
corroborated cohort rather than counting each witness twice.
Omit the actual first word. For every remaining lowercase ASCII
word, record all maximal contiguous literal `i` and `e` runs,
including word-edge runs and every length. No word-length limit,
supplied total length, selection for doubled signs, merging of runs
across spaces or edits to original representations. Retain every
original strict line identity and excluded-word count.

The stationary-extension family chooses a continuation probability
p at the start of a run. After each emitted sign, repeat that sign
with the same probability until the run terminates. Allow any
distribution for p, including dependence on unobserved fixed
context, word style, page, role or writer. Sampling or externally
censoring by realized run length is outside this family. A true
word-end rule that changes continuation with elapsed length also
falls outside it. Let S2=P(K≥2) and S3=P(K≥3) for a uniformly
weighted draw from the specified run population. This family
requires S2=E[p] and S3=E[p²], so D=S2²−S3≤0. Mixing groups
also preserves the inequality. A length choice or run-age dependent
continuation may violate it. No independence of actual words is
needed to state this necessary population moment condition.

On the three-category distribution of one, two, and at least
three signs, total variation t can move each tail probability
by at most t. Squaring S2 changes its value by at most 2t.
Consequently a positive observed D gives D/3 as a conservative
distance from all stationary mixture distributions. It concerns
the empirical moment, not a population confidence lower bound.

## Frozen scope and decision

Analyze each sign separately in both full witnesses and the
exact shared-tail cohort. Require at least 200 runs in 20 physical
groups per full view and 120 in 15 groups on exact shared tails.
Report the complete run length histogram and pooled values.
Primary S2 and S3 average the exact within-group rates equally
over groups with at least one run of that sign. Compute D from
the averaged moments. Keep every group count and all support
nonpasses. Score only supported cells.

For each cell preserve 2,000 whole-group resamples at seed
1621000 plus ten times channel index plus sign index. Compute
the nonlinear D from each resampled pair of group-weighted moments.
Use nearest ranks 50 and 1950 for the descriptive range.
A sign meets the obstruction decision only if exact D exceeds
.03 and the lower endpoint exceeds 1e-10 in all three cohorts.
Both signs are declared in advance. A nonpass leaves the tested
obstruction unsupported and gives no general adequacy or equivalence
claim. These are related, repeatedly used TRAIN observations.
Unrecorded variants and transcription-induced run lengths remain open.

Verify run extraction by independent grouping and regular expressions,
constant and heterogeneous stationary controls, fixed-length counterexample,
word edge and long run retention, paired scope, support refusal and
complete audit output. Use the actual gzip JSON Lines framing.
Expected under a minute per phase, hard caps 180 s, 512 MiB, 16 MiB
final and 4 MiB progress. Preserve first failures and retire unused
