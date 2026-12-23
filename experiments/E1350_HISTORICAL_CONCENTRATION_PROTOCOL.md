# E1350 — Does within-sequence exact repeat concentration occur in known writing?

4 November 2026. Cycle 55 block 5. Freeze before new passes.

E1347 showed that Voynich's line inventories give more repeat
opportunities than its physical group pools, an excess missing
from two free generators. E188 measured native line concentration,
and E1339/E1340 tested exact repeats at specific distances in one
known-writing control. Here the endpoint is all unordered
same-length pairs within a line or conservative reading run. A
positive excess in known writing would limit the specificity of
line concentration as a mechanism clue. A near-zero control with
a positive Voynich excess would preserve a contrast for this edition.

Use the exact E1339 native shared lines and historical paired E013
run inputs. Keep their original admitted groups and omit the first
word of every line or run. Never join separate runs. Use literal
codepoint lengths and exact spellings. Build each physical group's
pool from its admitted tail words, including singleton tails. At a
same-length pair within a line or run, forecast equality with the
chance of two identical words drawn without replacement from its
group's corresponding length pool. The reference uses the full
group's vocabulary, including the target sequence. This is a
conditional inventory comparison and has no chronological claim.

Use equal weights over common cells defined by exact word length,
tail size 2–3, 4–6 or at least 7, and reference probability below
.01, .01 to below .05, .05 to below .15, or at least .15. Require
five pair opportunities per reading per cell, five common cells,
150 matched pairs and 15 groups in each reading. Retain full
opportunity and unmatched counts. If any support gate fails,
stop before estimating effects.

Compute observed minus expected repeats per matched pair. Use
2,000 fixed whole-group resamples, seeds 1350000 and 1350001,
shared across each corpus's two readings, with fixed cell
weights renormalized per draw. Compare corpus means with equal
weight on their two readings. A positive excess requires a mean
above .005 and lower range above zero. First require positive
excess in both Voynich readings. If both historical readings
also meet it, report occurrence in known writing. If both historic
ranges are contained in ±.005, report a contrast with a near-zero
control. Otherwise unresolved. A native gate miss leaves the
original conditional E1347 result intact. The shared control is
one edition and its run selection differs from Voynich lines.

Four exact SHA histories were unknown within index coverage,
reconciled with E013, E1165, E1265 and E1339. One checksum-verified
pass of each of the two E1165 TRAIN frames and two E013 derived
archives per phase. No raw, protected, image, external, nested
verification or generated checkpoint input. Check exact reference
probabilities, support and both group estimators. Local CPU,
expected under 30 seconds per phase, caps 300 seconds and 32 MiB.
Preserve original failures, retire unused passes and save only
numeric aggregates.
