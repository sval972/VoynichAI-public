_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# D–H · Source gate and fixed numerical rules


## D · Access and version audit

The [working group index](https://www.intcal.org/curves.html) separately links these Northern Hemisphere atmospheric tables and [publication metadata](https://www.intcal.org/publications.html). Public index reading only, no redistribution. Exact local response SHA-256 (Chicago date above, under .cache/dateguidance20261223) for ic.html is `f26629c9518588ae9a4d27d12f7c64b8f6e9cbccc99928e739220cd537712572`, for curvecitations.html `afe1faf029bee2e9198713ff8d26a493e291faa6dfb598f7c441c4e8b764344e`. The following references identify products. No inference from an article licence to data permission.

|Index link name|Working group citation|Table decision|
|---|---|---|
|intcal04.14c|[Reimer et al. 2004](https://www.intcal.org/publications.html#reimer2004itr), 46(3), 1029–1058|No explicit table reuse terms verified. Omit.|
|intcal09.14c|[Reimer et al. 2009](https://www.intcal.org/publications.html#reimer2009imr), 51(4), 1111–1150|Same gap for this edition. Omit.|
|intcal13.14c|[Reimer et al. 2013](https://www.intcal.org/publications.html#reimer2013imr), 55(4), 1869–1887|Same gap for this edition. Omit.|
|intcal20.14c|[Reimer et al. 2020](https://www.intcal.org/publications.html#reimer2020inh), 62(4), 725–757|Same gap for this edition. Omit.|

Neither the index nor the edition references or targeted rights searches established an explicit grant covering the named tables. This is not evidence of a prohibition. Zero data files retrieved. No file hashes, columns, numerical grid or uncertainty meanings certified. Conventional BP and calendar BP are distinct [reporting scales](REPORTING.md). In the proposed CE range calendar age referenced to 1950 increases toward the past, e.g. 800 → 1150 → 800, 1900 → 50 → 1900. This round trip cannot convert a conventional determination. Even marginal standard errors by node would not specify cross-year covariance. No 300…900 calibration comparisons, original-node results, interpolation effects, boundary or rounding claims for real editions. The missing permission and table definitions block those comparisons.

## E–F · Invented laws and reporting

Run all 3 prescribed references plus a constant 50, each t=0…100, with errors 1 or step 1/4 (meaning 1 before 50 and 4 at and after 50), readings 30…70 by ten and errors 2,5. Equal annual prior. Gaussian weights exp(−residual²/(2V))/√V, V=sum of independent variances. Retain 50 significant decimal digits for each distinct mathematical weight, checked at 75 digits. Distinct (V, residual²) keys must not tie numerically. Convert finite decimal weights to proportional integers. Compare to direct binary64 normalized probabilities within 1e−12. No epsilon tie grouping.

At 68 and 95 percent use first CDF crossings at each equal-tail quantile (inclusive), all values tied at the highest-mass cutoff, and **all** shortest contiguous solutions reaching the level. When one output is needed use earliest shortest, count ties and examine nesting over all solutions. Save mass and span facts for all solutions. Report total variation, set intersection and union, components and mass on the previous span when switching from constant to step error for the same law/observation. Highlight changed endpoints with absolute change in mass on that same old span ≤0.01, descriptive only. No rounding of calendar points. Check reversal (quantile equality caveat), integer grid relabeling, all ties and exhaustive tiny weights.

## G · Shared reference

On index 0…100, likelihoods with mean t plus one normal reference error. Use n=2,4, all measurement errors 2 or alternating 2,4, readings 50 with final shift 0 or 4, reference SD 0,1,2,6. Uniform or weights t+1. Compare integrating one offset to analytic single pooling with normalization. Check likelihood cross-sections by deterministic Gaussian quadrature on the conditional standardized offset (symmetric trapezoid ±10, step 1/32), relative allowance 1e−11. Compare independent offsets and repeated prior by total variation.

## H · Generative coverage

Use the three nonflat references and both error designs above. Round the noisy reading to nearest integer, saturating at 0 and 100, so both tails are included. Use symmetric normal half-step tail values to 40 significant digits (cross-check at higher precision), then difference adjacent boundaries to define an exact finite mass table. Zero-width ties never created by near-equality thresholds. Perform all choices on integer masses, retain both extreme bins and include no conditional inference on rare outputs. Use both generating and analysis priors, uniform or t+1, in every pairing. Compute fixed-year coverage, mean count, span and omitted analysis mass, plus union envelope results. Check under matched priors by summation in the opposite order. Verify independently on tiny rational laws. Tied shortest sets use earliest as above. All scopes are mathematical examples only.
