# E1331 — Does continuation need detailed sign choice or detailed stopping?

4 November 2026. Cycle 52 block 1. Prospective TRAIN comparison.

E1329 restored a continuation gain under both observed transcriptions by
adding fitting lines on existing IT faces. Continuation rows decide both
which sign to write if the word continues and whether to emit a space
or end the line. To test where detailed context helps, cross these
factors in two otherwise identical normalized laws. E1182 tests the
direction of an age-dependent stopping rule with fixed glyph choice.
E1187 tests a terminal-word adjustment, and E1325 switches whole rows.
Neither isolates these two factors in the fixed-length sequence law.
More fit-size variants or validation transport would leave this distinction
unanswered. Select the factor comparison and defer both alternatives.

## Fixed arms and decision

Rebuild the exact E1329 IT-trained GLOBAL and FULL snapshots from all
eligible IT TRAIN lines on the matched faces, using the archived consensus
labels and original excluded folds. Apply the frozen E1329 ROLE vectors.
No new fitting. Independently audit their margins. Evaluate both
transcriptions of the 679 held-out locations in 43 groups.

Both hybrid arms use ROLE at line onset and after SPACE. At a
continuation context, CHOICE uses the FULL conditional distribution of
glyphs given continuation and the ROLE probabilities for SPACE and EOS.
STOPPING uses the ROLE conditional distribution of glyphs given
continuation and the FULL probabilities for SPACE and EOS. Scale the
conditional glyph distribution to the complement of the two stop
probabilities. Compare both to ROLE and to the old detailed continuation
endpoint. Also score the old detailed onset endpoint to reproduce the
E1329 continuation-minus-onset result per group within 1e-8 bits per line.
No probability can migrate across the two outcome blocks.

Recompute each law's first-word absorption, original total-count and
exact tail-length normalizers. Keep the first word latent and integrate
one class per group. Primary effect is CHOICE minus STOPPING in bits
per line, equal group weight. Positive and negative decisions require
both witness means beyond ±.15 in the same direction and corresponding
central 95% ranges excluding zero. Both ranges wholly inside ±.15
indicate practical equivalence. Otherwise unresolved. Preserve paired
2,000 PCG64 draws with seed 1331000, pooled scores, hybrid gains over ROLE
and shortfalls from the detailed endpoint.

The fitted models use IT training text, and the two observations are
related witnesses of one manuscript. Known lengths still allow stopping
probabilities to affect the relative likelihoods of different spellings.
The test separates factors in these laws and cannot identify an actual
scribal operation or a physical word boundary.

## Sources and execution

Six SHA history checks returned unknown in bounded coverage. Manual
reconciliation uses E1165/E1151 and E1317/E1329 closure records. Each
phase may read both E1165 TRAIN frames, the E1151 parameter bundle and
its corresponding E1317 and E1329 numeric archives once. No original
annotation source, raw or protected material, images, network or replay
of nested verifiers. Audit exact factorization with an independent
construction and recompute scores. Local CPU, two to five minutes
expected per phase, 480-second cap and 32 MiB per phase. Preserve
original failures and retire unspent reads. Store aggregate scores and
support only.
