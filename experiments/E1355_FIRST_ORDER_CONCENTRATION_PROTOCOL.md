# E1355 — Is single-step local composition sufficient for the concentration residual?

4 November 2026. Cycle 56 block 5. Freeze before new input passes.

E1354 found the within-line concentration residual inside the
sealed order-two reference ranges in both readings. The reference
supplied each original line's short transition counts. Ask whether
the weaker first-order reference also retains the residual.
If order one misses and order two does not, the extra order-two
constraints matter for this endpoint under these fixed references.
If both retain it, single-step composition is sufficient for
this conditional diagnostic. The counts are supplied in both.

Use the exact two E1165 TRAIN frames. For each line preserve
the first two and last two original characters, including any
spaces there. The E1137 START and EOS counts already force
those edges. Preserve exact within-line single-step transition
counts, including space. All glyph and space counts, line
length and word count then follow. No length template for each
word is supplied. Keep all groups and all lines.

Use the unchanged E1137 exact sampler and independent oracle.
Freeze the first and last character outside the sampled interior.
Encode the interior by mapping spaces to underscore, placing
a separator bar after each encoded symbol. The order-two event
classes of the encoded string correspond one-to-one to
first-order trails on the interior. Triples of symbol/bar/symbol
give single-step counts. The intervening bar/symbol/bar triples
fix alternating structure and are determined by symbol counts
and the fixed endpoints. The START and EOS events fix the
interior endpoints. Thus the sampler's uniform distinct-string
law decodes to the exact desired class. Neither encoding symbol
occurs in the source alphabet. Verify both decoded endpoints
and all single-step counts independently for every draw.

Generate 39 fixed cohorts, seeds 1355000 plus one million times
view index, plus 1,000 times fold, plus cohort index. Reuse
E1354's exact observed and cohort statistic, denominator,
geometry support, reference interval and one-per-1,000 margin.
Require the same 2,257 observed lines and reproduce the exact
sealed E1354 observed group statistics before drawing. If both
first-order residuals meet the within-range and point-margin
criterion, report retention at order one. If both miss in the
same direction while E1354 retained the effect, report an
order-specific conditional contrast. Other outcomes remain
unresolved. No equivalence, generation adequacy or independent
confirmation follows. Group vocabulary is recalculated for each
cohort. Old generation, folds and scope remain immutable.

One new checksum-verified pass per E1165 frame per phase, and
one numeric E1354 producer packet pass per phase. No old
generated checkpoints are read or old sampling runs replayed. Two literal SHA
histories were unknown within coverage, reconciled with E1165
and E1354. No raw, protected, image, historical or external
sources. Local CPU, expected under two minutes per phase,
300-second and 32 MiB caps and unchanged 100,000 Wilson steps
per sampled line. The encoded 4,096-event cap admits original
line lengths at most 2,050 characters. No censoring or threshold
rescue. Save numeric aggregates, per-fold sample hashes and
source receipts. Preserve original failure and partial progress.
