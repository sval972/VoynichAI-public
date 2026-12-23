# E1352 — Repeat concentration among words with unchanged spans

4 November 2026. Cycle 56 block 2. Freeze before new input passes.

E1351 compared the original split and join policies at identical
loci. Join showed positive concentration, while the paired
difference and joint robustness remained unresolved. A stable
core and an ambiguity-dependent explanation make different
predictions for words whose exact glyph intervals survive both
policies. This test concerns that common subset. It does not
repeat the original comparison or select a preferred policy.

Use the exact E1168 paired projection of 525 lines and 686
exclusions. For each policy map tokens to half-open zero-based
intervals in the unchanged line glyph stream. Retain a token in
the common subset if both policies give the same start and end
coordinates. Verify its spelling and first/interior/last role
agree, without changing either view. Keep whole-line identity.
Two retained words can be separated by omitted spans. Consider
all unordered pairs on their original line and never treat them
as adjacent after removal. Count same-length pairs and observed
exact matches for stable pairs and all other pairs separately
in both policies.

For the primary concentration estimate pool only stable words
within each physical group, separately by length and original
slot role. For same-length within-line pairs of stable words,
compute the exact E1351 length-and-role-preserving expectation.
Use without-replacement match probability for two slots of one
role and a frequency dot product for two roles. Keep stable
tokens on all admitted lines in the pool, even if a line
supplies no pairs. Keep support and repeat counts from affected
pairs as descriptive coverage. Those pairs receive no effect test.

Require at least 500 same-length stable pairs in 20 groups and
200 stable pairs in 15 groups with reference probability
strictly between zero and one. Otherwise withhold effects.
After that gate, calculate observed minus expected repeats per
1,000 stable pairs. Divide within physical group and average
groups equally. Retain deterministic pairs and groups with
pairs but no fractional reference. Use 2,000 whole-group draws
with seed 1352000. Positive concentration requires a point
estimate above five per 1,000 and positive lower range. Near
zero requires the entire range within ±5. A negative contrast
requires a mean below −5 and negative upper range. Otherwise
unresolved. This can establish an excess within a stable subset
without showing that the result applies to uncertain spans or
settling the E1351 policy difference. Neither policy establishes
physical spacing.

One literal SHA history returned unknown within coverage,
reconciled with E1152, E1168, E1254 and E1351. One checksum-verified
derived TRAIN frame pass per phase. No raw, protected, image,
historical or external source. Check independent interval
construction, exact reference and membership, plus resampling.
Local CPU, expected under 30 seconds per phase, caps 300 seconds
and 16 MiB. Keep original failures and retire unused passes.
Save numeric records and exclusion identities without spellings.
