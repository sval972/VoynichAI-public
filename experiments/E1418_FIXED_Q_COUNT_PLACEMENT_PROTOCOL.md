# E1418 — Do q openings attract at an exact supplied line count?

Cycle 69 block 3. Select local placement after E1417's unresolved
shared-state comparison. A line-wide multiplier on q odds cancels
when the exact q count is supplied. Adjacent attraction or
avoidance still changes which slots receive those q openings.
E1249 tests adjacent y cues at fixed margins, not q-to-q placement.
E1417 predicts the full vector without supplying the count. Park
new latent-state strengths and new source acquisition.

Use E1416's exact scored slots and off-fold BASE probabilities,
reconstructed through E1417's verified joins. Each line supplies its
observed q count k. At a fixed k, BASE weights a vector by the product
of q odds at its positive slots. ATTRACT and AVOID multiply this
weight by 2^A and 2^(-A), respectively, where A counts adjacent
positive pairs among consecutive scored slots. Normalize each law
over all vectors with k positives. These are conditional models,
with local junction, target length, position and count supplied.

Retain all line identities. The score denominator is the lines
where A can vary, exactly 2 <= k < n for n scored slots. Other
lines have identical probabilities under all three laws. Require
80 variable lines in 12 groups per witness. If either witness
fails, report support only. Equal-group bits per variable line,
2,000 paired resamples, seeds 1418000/1. ATTRACT_GAIN or AVOID_GAIN
requires the named law to beat both alternatives by >.02 bits with
positive lower endpoints in both witnesses. SMALL_LOCAL_GAPS
requires both tilted-versus-BASE ranges inside [−.02,.02] in both.
Otherwise unresolved. Report observed and reference adjacent pairs
descriptively. Use the E1416 near-zero group rule.

Use both exact E1165 derived TRAIN frames and the phase-specific
E1416 ledger, six passes. E1404 source-history and E1165/E1416
records establish reuse. Producer uses forward Bernoulli mass
and accumulated pair moments. Auditor uses backward exact odds
and rational moments. Check small exhaustive normalizers, count
conditioning, uniform odds-tilt invariance and variance support.
90 seconds and 4 MiB per archive. No raw, annotation, protected,
image or external material. Preserve failures and retire unused
passes.
