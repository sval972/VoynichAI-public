# E1203 — Does useful word position count grouped glyphs or typed characters?

Cycle 27 block 3. Registered before implementation and new TRAIN input reads.

E1198 and E1199 established a useful positional feature. E1195 changed both
the representation and the scored symbols, and did not establish robustness.
E008 compared lengths under different units. E1200 measured historical paired
position differences. None compares two causal position counts at identical
native glyph histories and outcomes. Select this explicit competing-clock
test. Reject a repeat of E1202's type mask and defer new physical readings.

Use only the exact E1165 TRAIN frames, one producer and one auditor pass per
witness. Hash lookups missed the bounded index. Manual review establishes
E1165, E1182 and E1198 roles and closed uses. Same whole-line admission,
longest-match grouped units, f2/f7 exclusions and physical folds. Preserve
original identities and supplied first word and count. No protected input,
other corpus, external stock, image, or new representation of outcomes.

For a target grouped glyph, GROUPED position is one plus the number of grouped
units already emitted in its word. LITERAL position is one plus the number of
typed codepoints in the already emitted units. Neither uses the length of the
target glyph, future word length, or preceding words. Histories and targets
are always the same E1182 glyphs. Use the same training events for both
counts, where both positions are in 3–7. Fit E1198 separate-effects tables
with the identical pooled separable prior, four pseudo-visits per address,
and the same E1192 tolerance and iteration cap. The prior uses all interior
training events. The two fits have the same number of strata and parameters.

Compare predictions only at query events where both positions are in 3–7
and differ. This restriction is determined by the available prefix. All
other predictions, including stops, are shared. The primary rate is GROUPED
minus LITERAL in bits per shifted target, equal leaf weights. Retain its
per-all-tail-glyph contribution and each model's gain over the common pooled
separable reference at the same shifted targets. Before scoring require
600 shifted targets and 20 groups with at least ten per witness. No position
or subset changes if support fails. Preserve every leaf and excluded line.

`GROUPED_ADVANTAGE` requires mean > .005 and lower paired bound above zero
against LITERAL and against the pooled reference in both witnesses. Use
the symmetric rule for `LITERAL_ADVANTAGE`. Otherwise unresolved. Use
2,000 paired leaf draws, seeds 1203000 plus view index. A difference concerns
the tested predictive count in this transcription. It need not reflect an
actual counting operation or establish physical glyph boundaries.

Qualify causal offset, changed and unchanged cases, identical fitting totals,
support and normalization. Audit independent segmentation, prefix summation,
counts, scaling order and score arithmetic, including all fixed draws.
Forecast under one minute and 16 MiB output, hard caps 600 s and 128 MiB.
Preserve partials and close consumed or retired passes without retries.
