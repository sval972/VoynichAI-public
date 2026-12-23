# E1226 — Do hidden-count models support the recorded line segmentation?

Cycle 31 block 6. Freeze before opening numeric result bodies. See the
[decision](20261104_CYCLE31_HIDDEN_COUNT_MASK_DECISION.md). The whole-leaf
observed count vector scored in E1205 and the fixed-count mask in E1204
are different from the marginal mask of one line when all counts are hidden.
Test that marginal for the same unspaced observations.

Use one pass per view and phase on exact numeric E1204 and E1205 outputs,
bound to the completed receipts. No E1165 frame, text or physical source
is read. Reconcile E1204/E1205 identities, exposures and fixed parameters.
Keep the exact 2,137 lines and 86 witness-specific groups. E1225's
individual-gap failure remains closed. No attempt to recover a gap
posterior, choose a best mask, or fit a model.

Let x be the tail count minus two, with the same shifted Poisson and
shared shape-two Gamma law per leaf used in E1205. For each model and
line, take the unspaced likelihood at every count from its sealed
spectrum and subtract log(x!) in natural-log units. Multiply those
polynomials and apply the original Gamma moments in log space.
The coefficient for a line's proposed count times the integrated
product over all other lines gives its count posterior numerator.
The denominator is the unchanged whole-leaf likelihood. Use exact
summation in floating-point log space without a cutoff. Check the
complete posterior at every line and recover E1205's marginal
likelihood, known-count factors and archived recorded-count-vector
prior. The auditor reverses the line order and contracts the
outside probabilities in a separate calculation.

The recorded count is used only after obtaining the full line count
posterior. Add its log probability to E1204's archived log probability
of the recorded mask conditional on that count. Use the two designated
columns of the fixed three-model archive, POOLED_FULL and AGE_SEP.
Verify identities, hashes, dimensions, and the whole-leaf accounting
of the recorded count and mask terms. Report each model's median
recorded-mask mass and fraction above one half, where the recorded
mask is the unique most probable mask. A lower mass gives no MAP
verdict. These are probabilities for one line at a time, not products
of independent line posteriors.

Primary AGE_SEP minus POOLED_FULL in bits per complete line mask, with
equal physical group weights and 2,000 paired draws, seeds 1226000/1.
Require mean gain above .05 and a positive lower bound in both views
for MASK_ADVANTAGE. Otherwise MISSED. Preserve the count and within-count
contributions and all-tail denominators. A positive comparison shows
higher probability on the annotated masks under this shared count
model. The first word, grouped glyphs, and training annotations remain
supplied. It establishes neither physical spaces nor a reading.

Check exhaustive tiny-leaf posteriors, single-line and impossible-count
cases, model-axis and unit contracts, and score decomposition on invented
data. Forecast under 90 seconds and 32 MiB output per phase. Caps 600 s
and 128 MiB. Preserve original partials and retire unused passes without
retry. No raw text, protected data, new images or external access.
