_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1218 — Does documented abbreviation change the word-end advantage?

Cycle 30 block 3. Freeze before any new historical archive pass.

E1213/E1215 found a word-end advantage in the manuscript when the
length was known. E1216 shows that a local stopping law can produce
this direction without advance length selection. E1217 leaves the
FAC and DIPL readings of the same words differ at documented
abbreviations. E1200/E1201 compared onset position to a pooled glyph
pair predictor in this pair. They never tested end against start at
matched within-word glyph positions. Test whether the abbreviated
reading strengthens, weakens, or preserves that edge comparison.

Use one pass per phase on the exact E013 aligned archive from E1200,
SHA256 `3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d`.
Its hash history lookup missed the bounded index. Manually reconcile
E013, E274 and E1200/E1201 identities and prior exposures. Retain the
59,158 accepted pairs, including 21,275 marked changed and 37,883
unchanged, all 4,068 exclusions and 123 original page events. Use the
same page hash folds and fold-specific top-22 exact Unicode codepoint
mapping plus one other category, shared across readings. Preserve the
original edition and pairing. No raw source, TEI, new historical work,
Voynich text, images or protected data.

The two models use the same preceding two codepoints and supplied
length. Compare START versus END in the exact E1213 matched window
3–7 from each edge, with both clocks fit on the same events in each
reading and scored only where they disagree. The common pooled
separable prior uses all interior fitting events, with the original
half-count and four pseudo-visits per address. Both models have five
strata. Keep START/END versus pooled as controls. Score all eligible
words, with differences zero outside the matched window. Retain both
differing-target and all-codepoint denominators. FAC and DIPL may have
different target positions and spelling because expansion changes the
word itself. This test measures the effect on the complete diagnostic,
with no claim that length or context alone caused any difference.

Before scoring require at least 100 paired pages with differing
targets in both readings and 500 differing targets per fold and
reading. Preserve noncontributing pages and identities. Primary
effect is FAC minus DIPL in END-over-START bits per differing target,
paired by page and weighted equally, using 2,000 draws seed 1218000.
Classify FAC_LARGER or DIPL_LARGER when the paired mean exceeds .005
in that direction and the range excludes zero. Otherwise UNRESOLVED
or UNASSESSABLE_SUPPORT. Report whether each form's END beats START
and POOLED at the same .005 margin and positive ranges, and preserve
all signed diagnostics. A FAC advantage would show that documented
abbreviation strengthens this measure in the one edition. A DIPL
advantage would contradict that directional prediction in this control.
Neither identifies a Voynich language, an abbreviation system, or a
cross-language discriminator. No second edition or rescue after scoring.

Qualify exact paired admission, reflected position selection, identical
clock event totals, shared alphabet and paired score arithmetic. Audit
independent event construction, scaling order and group resampling.
Forecast under 90 seconds per phase, 192 MiB decoded input and 32 MiB
output, caps 600 seconds and 128 MiB output. Preserve failures and retire
unused passes without retries.
