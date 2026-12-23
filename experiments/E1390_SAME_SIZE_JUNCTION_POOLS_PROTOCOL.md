# E1390 — Does adding Currier A help more than adding Currier B?

Cycle 63 block 5. Freeze before reading phase-specific derived TRAIN archives.

## Decision

E1389's pooled model had the best average opening predictions. Pooling used
twice as many original donor events, despite assigning the pool the same total
weight as a single donor. A larger sample of B alone can reduce estimation
noise. If A contributes transferable information beyond sample size, adding A
should beat adding the same number of new B events. Select this comparison.
Park new smoothing, a new receiving population and another two-glyph choice
test. E1388 compares equal-size single donors. E1389 did not have the larger
B-only comparator. Preserve both studies' original decisions.

## Frozen contrast

Use each phase's E1387, E1388 and E1389 numeric outputs. Reproduce E1389's B
events, original folds and roles, receiving marginals, 32 donor samples and
all shared and own per-group score sums. For each fold, role and sample, let
n be the original equal budget. Keep the first n B events by E1388's exact
hash ranks as the common donor. SHARED keeps its original n A events. B_POOL
replaces those A events by the next n B events in the same rank ordering.
Require at least 2n B events in every relevant role and fold in both views,
and the original E1389 gate, before fitting either view. Failure is support
only. Do not discard a role or change the budget after inspection.

Give all pooled events weight one half, retaining the original half-count
per cell. Calibrate both models to the same off-fold B glyph marginals using
the E1389 algorithms. Score every original B opening glyph without candidate
choices. Average log scores over the 32 donor samples. The primary contrast
is SHARED minus B_POOL. Report both pools over OWN and over MARGINAL, with
exact contrast accounting to numerical tolerance. Decompose the primary
contrast into prediction of the q flag and the glyph within that flag.
This diagnostic does not supply the q flag to either model.

Use equal physical-group weights and 2,000 paired resamples, seeds 1390000/1.
A_CONTRIBUTES requires both primary means >.01 bits per boundary and both
lower bounds >0. B_PREFERRED mirrors this. SMALL_POOL_GAP requires both
ranges within [-.01,.01]. Otherwise UNRESOLVED. Report finite donor-draw
point ranges separately. Equal counts do not match group diversity, glyph
support or effective independence. This is a predictive comparison on reused
TRAIN evidence. No historical or language attribution.

## Verification and scope

One pass on each of three exact phase-specific derived TRAIN numeric files
per phase, six total. Verify the original sample seals, full-alphabet score
sums, new disjoint sample size and identity, calibrated margins, odds and
score accounting. Reuse E1388's sort and heap paths and E1389's independent
scaling algorithms. Record new sample digests and numeric group results.
Qualify on invented identical and contrasting pools and gate failures.
Cap each phase at 90 seconds and 4 MiB per decoded input and output. Preserve
partials and retire unused passes after failure. No original frames, raw,
protected, images, retrieval or earlier verifier runs.
