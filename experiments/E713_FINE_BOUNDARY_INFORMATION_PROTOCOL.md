# E713 — Fine endpoint information under whole-word conditional references

Prospective 16 October 2026, after E712 completion. Distinct question: does
symbol-specific boundary information exceed what the same line inventories
and endpoint positions produce? E712's coarse END/START rate is not this test.
E010 used a different column-partner reference; do not overwrite its findings.

Use exactly E712's eight strict TRAIN configurations, frozen classes, source
records and memberships. No additional source, cohort, threshold, symbol
selection, tokenization change, repair, holdout read, or external calibration.
Freeze E712 manifest/retention plus the exact source, preference and table
artifacts used. Shared configurations are overlapping sensitivity views, not
eight independent replications. No historical hypothesis rejection registered.

P1 source-free qualification: >=12 fixtures verify source adapter/order scores,
short-line cases, duplicate occurrences, unchanged endpoints under FIXED_EDGE,
and exact expected boundary tables against exhaustive small complete-word
permutations. For n freely ordered words the expected (x,y) count is
(F_x I_y-W_xy)/n, where W is the same-word final/initial count. For fixed first
and last words and m>=1 interior words, add the interior free-order expectation
to first_final→I/m and F/m→last_initial. With m0, one deterministic edge remains.
Physical lines of 0/1 words have no edges. Expected matrices sum over lines.
E709's information calculation on rational expected tables uses exact common
denominator scaling to integer counts; it is MI(E[counts]), not E[MI(counts)].
The nonlinear distinction must remain explicit in reports.

P2 for each of 8 configurations x FREE/FIXED_EDGE, draw exactly 1,024 reference
replicates, no adaptive tail extension. For config index k in E712 configurations
order, mode j=0(FREE),1(FIXED_EDGE), replicate r=0..1023, use independent
CPython random.Random(713 + 1000000*k + 100000*j + r). Traverse full source
lines in sorted locus order. Uniform shuffle of occurrence indices for all
positions or only positions1..n-2; no new inter-line boundary. Preserve the
seed, runtime version, full sparse boundary table, all seven E709 terms, and
SHA256 of occurrence index orders (unsigned 32-bit little-endian indices,
concatenated, line lengths/order available from frozen source) per replicate.
Never refit classes inside a draw: their endpoint inventories are invariant.

P3 report for every information term: observed finite TRAIN value, reference
mean, reference 2.5/50/97.5% linear-interpolated sample quantiles, signed
observed-minus-reference-mean, and descriptive upper-tail Monte Carlo rank
(1 + count(reference >= observed - 1e-11))/(1024+1). The tolerance gives
conservative tie handling consistent with the frozen numerical comparison
tolerance. Primary descriptive outcomes total MI and within-fixed-class MI;
show all terms without selecting a favorable result. This is conditional
reference diagnosis, not language identification, semantic evidence or a
calibrated population error rate. A 1/1025 rank is resolution-limited, not zero.
Also retain exact expected tables and their MI decomposition for each mode.
No claim that expected-table MI subtracts all finite-sample bias.

P4 independent audit reconstructs every native line projection from frozen
TRAIN rows/membership/classes, replays every seed/order, independently builds
all sparse tables and order hashes, and checks all terms using the E709
entropy oracle (1e-11 bits). Exact expected tables checked via independent
per-position event counts / without-replacement pairs. Recompute all summaries
and fixed-endpoint invariants. No production E713 module imported by auditor.
Freeze production before execution, output before audit, audit code separately.
Preserve any failure and original version; interpretation stops on mismatch.

Expected local CPU 2–6 minutes per phase, hard 600s per phase, 128MiB outputs;
checkpoint one complete configuration/mode file at a time. Notify before run.
Do not restart or extend caps on timeout; preserve partial results. Each
replicate is independently seeded and recoverable. STOP physical Disk154/
NTFS140. No GPU/Azure/install/network/reset/contact/publication. Plain-language
report and local commit; seal after all guards/logs close. Grid closes on
completion. Follow-up must ask a mechanism-specific question, not repeat
permutations to improve a tail number. Goal: continue until roughly1% allowance.
