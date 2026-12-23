# E1325 — Localize detailed profile context to word onset or continuation

4 November 2026. Cycle 50 block 5. Prospective TRAIN comparison.

## Candidate decision

E1323 and E1324 found that broad role weights recover much of the spelling
gain over constant weights. The remaining FULL advantage over ROLE is
unresolved under the two-witness rule. Test a concrete distinction within
that remainder. If the useful class difference concerns how words begin,
detailed onset rows should outperform detailed continuation rows. If it
concerns spelling or stopping after the first sign, the reverse should hold.

E1172 tested whether a stored first glyph helps predict later glyphs, and
E1198 tested interior age-controlled interactions without the class contrast.
E1259 decomposed word-order scores after supplying edge glyphs. None is the
present comparison between complementary sets of class-specific rows in a
normalized tail law. Do not add a new position partition or fit. Another
validation read would add exposure before this distinction is tested on
TRAIN. No external source is needed for this decision.

## Fixed models and observation

Use two existing endpoints and two hybrids. FULL and ROLE are exact E1323.
ONSET uses FULL for the line's initial distribution and for the next glyph
immediately after SPACE, with ROLE everywhere else. CONTINUATION uses ROLE
for those onset rows and FULL elsewhere. The continuation rows also assign
SPACE and EOS, so their difference includes ending behavior. This comparison
measures predictive sufficiency of these row sets, not a causal share or
a test of actual pen movements. Recompute the first-word absorption and
original total-count normalizers for each hybrid. There is no retraining.

Use all 682/1,575 E1165 TRAIN lines, 43/45 original groups and 25,823/63,791
tail signs, the same excluded fits, literal EVA observations and single
shared class per group as E1323. Keep the first word entirely latent. For
each model independently divide the integrated spelling mass by the
integrated exact length mass. The common original count-vector term cancels
at this single-fit TRAIN comparison. Require FULL minus ROLE joint and
conditional equal-group means to reproduce E1323 within 1e-8 before
interpreting the hybrid result.

Primary effect is ONSET minus CONTINUATION in conditional bits per tail
glyph, with equal group weight, paired PCG64 group resamples (2,000 draws,
seeds 1325000 and 1325001), and linear central 95% ranges. ONSET advantage
requires both means above .005 and both lower limits above zero, and
CONTINUATION advantage uses the mirror rule. Ranges wholly within ±.005
in both witnesses indicate practical equivalence. Otherwise unresolved.
Report pooled means, joint and length-only diagnostics, each hybrid's
gain over ROLE, each shortfall from FULL, and the descriptive interaction
FULL + ROLE − ONSET − CONTINUATION. Preserve all negative groups.

## Source and run limits

Five SHA histories returned unknown within bounded coverage. The E1151,
E1165 and E1323 records establish exact prior identities, TRAIN role, prior
reads and closures. The two phases each get one new read of the E1151 bundle,
one read of their corresponding E1323 numeric archive and one read of each
E1165 TRAIN frame. No raw source, protected role, external request or
historical verifier. The numeric archive supplies frozen weights only.

Qualify on owned data. Independent spelling and length paths, an independent
check of row placement, and fit-margin verification precede the audit result.
Expected local CPU is two to five minutes per phase, with a 480-second
internal cap and 32 MiB output cap per phase. Preserve original partials,
retire unused reads after failure and retain aggregate group records only.
