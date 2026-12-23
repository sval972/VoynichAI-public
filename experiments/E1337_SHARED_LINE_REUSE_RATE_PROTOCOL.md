# E1337 — Does reuse propensity persist within a line?

4 November 2026. Cycle 53 block 2. Prospective TRAIN comparison.

E1336 found that two fixed-rate reuse laws beat local spelling alone.
The growing donor pool led the recent donor in point estimates below
the practical margin. Keep the pool fixed and test whether the
propensity to use it persists within a line. A shared state predicts
that evidence of reuse changes forecasts for later words. Redrawing
the state at each slot predicts no such change. E1210 holds one
candidate word across a line. E1159 and E1165 integrate a group-wide
rate against different word laws. This experiment fixes donor
distributions and the prior mean, and changes only the rate lifetime
inside the line. Defer new donor grids and validation.

## Frozen comparison

Reuse E1336's exact normalized base forecasts, enlarged IT fits,
held-out folds and same-length occurrence pool. Provide exact tail
lengths and the actual preceding prefix before each target. Leave
the first word latent. For SHARED choose rate 0 or 1/64 with equal
prior weights once per line. Keep that rate through all targets and
sum the two complete line probabilities. REDRAW selects the same
two rates independently at each slot, exactly reproducing E1336 POOL
with mean 1/128. This symmetric two-state contrast is fixed in advance.
Neither law receives latent copy labels or the full inventory.
With no eligible donor, the original base forecast applies under
either state. Score every visible word. Reset the rate prior each line.

Require at least 100 lines in ten groups per witness with two or more
reuse opportunities before scoring. Preserve all 679 matched lines and
43 groups. Verify REDRAW-minus-BASE against E1336 per group to 1e-8 bits
per line. Primary SHARED minus REDRAW in equal-group bits per line.
Positive requires both means above .02 and both lower limits above zero,
with SHARED also beating BASE under the same rule. Negative uses the
mirror contrast and requires REDRAW over BASE. Intervals wholly inside
±.02 in both witnesses indicate equivalence for this fixed spread.
Otherwise unresolved. Report pooled scores and negative groups, with
2,000 paired PCG64 draws, seeds 1337000 and 1337001, central linear 95%
intervals. Compare direct line mixtures with independent sequential
posterior updating before each score. No tuned rate, state prevalence,
line class, or selected repetition subset.

## Sources and execution

Eight SHA lookups were unknown within bounded coverage. Manual
reconciliation uses E1165/E1151 and E1317/E1329/E1336. Each phase reads
the two E1165 TRAIN frames, E1151 bundle and matching E1317, E1329
and E1336 archives once. No original annotations, raw or protected
material, images, external action or nested verification. Source-free
checks include exact mixture identities and normalization. Local CPU,
two to five minutes expected per phase, 480-second and 32 MiB caps.
Preserve failures and retire unspent reads. Save aggregate statistics
and support only.
