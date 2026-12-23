# E1358 — Frozen word and glyph budgets at a specified line length

4 November 2026. Cycle 57 block 3. Freeze before new input passes.

E1357 could not compare archived word counts at exact glyph lengths
on enough common groups. E1128 found a complete-line score advantage
for a word budget over a glyph budget. Here compute the entire
word-count distribution directly, with the nonspace glyph count
supplied and the glyphs themselves summed out. Test whether the
word budget improves this count forecast and whether CONTINUOUS
predicts too many words at the actual length. The frozen RESET
comparison and E1357 support decision remain separate.

Use the two original E1165 TRAIN frames and exact ten E1124
CONTINUOUS model snapshots and ten E1128 budget-fit packets.
Verify original fit and evaluation indices and physical-group
folds. No refitting or target-model features. Let N be nonspace
codepoint count and K the number of recorded words. Compute
CONTINUOUS joint coefficients for N and K by summing all valid
glyph and space paths with that extent. Every transition to a
space must lead immediately to a glyph. It advances N and K
once together. A direct glyph transition advances only N. EOS
closes the line. Producer uses forward accumulated mass and
auditor uses backward remaining mass with independent model rows.
At each N require the sum over K≥3 to reproduce the existing
collapsed selected glyph-mass algorithm.

Normalize the coefficients over K=3 through N for the selected
CONTINUOUS law. The E1128 GLYPH budget multiplies every such
coefficient by the same factor at given N, so its conditional
law is identical. The WORD budget weights each coefficient
by the frozen prior on K divided by the original CONTINUOUS
unconditional K mass. Renormalize at the specified N. No finite
word-count template or supplied cuts enter any forecast.
Compute exact finite path sums in floating arithmetic, with
positive mass and independent agreement checks. Query N at most
256; no censoring, extrapolation or cap rescue.

Retain every line and group. Primary contrast is WORD minus
CONTINUOUS log score of the actual K, in bits per line. Use
equal physical-group weighting and 2,000 paired resamples,
seeds 1358000 and 1358001. A WORD advantage requires both means
above .02 and positive lower bounds. A CONTINUOUS advantage
uses the opposite rule. Otherwise unresolved. Report observed
minus predicted mean K separately for both models. Conditional
overproduction requires both means below −.10 words with
negative upper bounds. Near zero requires both ranges wholly
inside ±.10. Also report pooled and group results, without
using calibration to rescue the primary score. The models
receive N, so the result does not validate extent or full
line generation.

One checksum-verified read of each of the 22 named inputs per
phase. Both frame SHA lookups returned unknown within coverage.
Reconcile exact model and fit identities with the E1124/E1128
seals. No raw, protected, image, historical, external input,
archived generated lines or nested verifier. Local CPU, forecast
under 90 seconds per phase, caps 300 seconds and 32 MiB. Save
numeric distributions and identities without source spellings.
Preserve original failures and retire unspent passes.
