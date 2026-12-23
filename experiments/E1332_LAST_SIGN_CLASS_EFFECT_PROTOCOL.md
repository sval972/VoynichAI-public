# E1332 — Can the immediately preceding sign account for class differences in sign choice?

4 November 2026. Cycle 52 block 2. Prospective TRAIN comparison.

E1331's detailed sign-choice model led the stopping model in both point
estimates, with uncertainty crossing zero in IT. Its class differences
can depend on both preceding signs. Test a rival where class-specific
sign odds depend on the immediately preceding sign, with detailed
two-sign context shared through the original ROLE baseline. E1194 and
E1198 compare joint versus separated preceding signs without this class
contrast and sequence conditioning. E1331 compares choice to stopping.
Further changes to stopping or validation transport would leave the
depth of class-specific choice unresolved. Select one fixed last-sign
rival and no age, strength or representation grid.

## Fixed law and test

Reconstruct the exact enlarged E1329 fitting counts and frozen ROLE
weights, consensus labels and class priors. Use the two E1331 choice
and ROLE rows as endpoints. The fixed interior control is ROLE everywhere
except after the first sign of a word, where it uses E1331 CHOICE. The
new LAST law changes only contexts with two preceding glyphs in the same
word. For each class and immediately preceding glyph, fit one vector
of multipliers to ROLE conditional glyph probabilities. Preserve ROLE's
space and end probabilities exactly. Outside the interior both LAST
and the fixed interior control use E1331 CHOICE.

Fit using the enlarged other-fold class counts of glyph outcomes only.
Apportion 20 pseudoevents overall per class/fold in proportion to GLOBAL
interior glyph-event counts. Use ROLE conditional glyph distributions
for the pseudo-observations and the original E1149 margin solver.
The last alphabet glyph fixes the gauge. No observed fitting context
for a preceding glyph means unit weights for that vector. Apply the
frozen multiplier to every interior row with that last glyph. Audit
exact row support and independent score gradients. Recompute original
total-K and exact-length normalizers with first word fully latent.

Use both original observations of all 679 held-out locations in 43
groups. Verify the exact E1331 choice-minus-ROLE endpoint in every group
within 1e-8 bits per line. Primary is CHOICE minus LAST, and secondary
is LAST minus the fixed interior control. Equal group weight, paired
2,000 PCG64 draws with seed 1332000, central linear 95% intervals. A CHOICE
advantage requires both primary means above .15 and positive lower
limits. LAST advantage uses the mirror rule. LAST is sufficient at this
margin if both primary intervals are within ±.15 and both secondary
means exceed .15 with positive lower limits. Otherwise unresolved.
Preserve secondary and pooled results. This is an explicit law contrast
under supplied lengths and annotations in fitting. It cannot identify
a historical sign or writing process.

## Sources and operating limits

Eight SHA histories are unknown within bounded index coverage. E1165,
E1151, E1317, E1329 and E1331 establish prior use and closed scopes. One
pass per phase on both E1165 TRAIN frames, the E1151 bundle, and matching
E1317, E1329 and E1331 archives. No original annotations, raw or protected
data, images, external access or nested verification. Source-free
checks first. Local CPU, two to five minutes expected per phase,
480 seconds and 32 MiB per phase. Preserve failures and unused-pass
retirement. Store only aggregate results, support and numeric weights.

An initial owned fixture contained no within-word continuation after
two signs and correctly stopped at the empty fitting support assertion.
The fixture was extended with eligible three-sign words before the
source-free checks were repeated. The scientific model and gates did
not change. There were no manuscript input reads.
