# E1656 — Multiple-stretch preference under every recorded ZL gap choice

## Inputs and common prefix

Read pinned E008 derived TRAIN once per phase and that
phase's audited E1653 TRAIN artifact once. Use only the
two ZL split/join policy token fields and ZL TRAIN word
counts from E1653. Verify exact digests. The checksum
lookups are UNKNOWN, with provenance documented in E008,
E1640 and E1653. E1654 and E1655 outcomes stay out of the
study. No raw, protected, images or outside access.

Use E1640's exact paired-line alignment and common prefix
exclusion. The two policies must have identical concatenated
literal letters, source identity and offsets, and JOIN
cuts must be a subset of SPLIT cuts. After the first JOIN
word boundary, keep every fixed cut and let every SPLIT-only
cut independently occur or disappear. Retain all unmatched,
discordant and fixed-tail dispositions. Use both ALL_PAIRED
and VARIABLE_TAIL, defined by at least one optional cut.

## Fixed conditional score and exact range

Reconstruct E1653's original physical-fold-excluded TRAIN
count tables. Use the original conditional CHAIN minus ONE
score on each candidate word, with the same role, literal
length L, occupied count K, and informative event R>=2 and
at least three feasible stretch counts. Empty training cells
use E1653's uniform prior fallback. The alternate readings
never change fitting counts. Round each log gain to the
nearest 1e-10 bit using the same frozen scoring kernel.
Audit an independent numerical implementation within 1e-11
before rounding. Score uncertainty from rounding is at most
0.5e-10 bit per word.

Use dynamic programming over all legal cut paths. For each
possible informative count retain its exact minimum and
maximum integer score sum. Combine line frontiers within
each physical group by convolution. A group is eligible
only if its minimum possible informative count is positive.
Keep other groups and dispositions. For each eligible
group take the smallest and largest ratio over the exact
frontier, then give groups equal weight. Those are the
sharp extrema over all cut choices in the eligible frame.
Also report intact JOIN and SPLIT scores on that frame.

## Frozen decision and qualification

Require at least 35 informative words in the worst allowed
reading and 10 robustly eligible groups per cohort. Score
supported cohorts and retain geometry in unsupported ones.
The joint robustness flag requires a worst-case mean above
.05 bits and lower group-resample endpoint above 1e-10 in
both. Use 2,000 paired draws at 1656000 plus cohort index.
The interval concerns recorded cuts and adaptive TRAIN.
No other segmentation, physical unit or meaning follows.

Verify forward and backward path dynamic programs, group
ratios against exhaustive invented alternatives, original
count law, same common prefix, support refusal, and actual
gzip JSON and JSON Lines. Exercise compact final encoding
at an invented 1,216-line roster. Checkpoint each supported
cohort. Expected under 30 s each. Hard caps 180 s, 512 MiB,
16 MiB final and 4 MiB progress. Four exact derived TRAIN
passes. Preserve first failure and retire unused passes.
No retry, new policy, threshold or source.
