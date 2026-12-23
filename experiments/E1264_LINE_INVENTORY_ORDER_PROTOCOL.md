# E1264 — Ordered and unordered word pairs at fixed line inventory

4 November 2026. Cycle 38 block 5. One producer and one auditor pass
on each exact E1165 derived EVA TRAIN frame. Both hash lookups miss the
bounded index. E1182, E1209 and E1255 document prior exposures. Keep
the fixed E1182 grouped glyphs and full-line eligibility, both views
and all exclusions. No raw, image, historical, protected or external
input, and no reopening of an earlier outcome grid.

In each admitted line, fix the complete first and last words. Supply
the original word multiset and each slot's first glyph, last glyph
and grouped length. Enumerate all distinct word sequences satisfying
these conditions. The complete words assigned to one slot bin may
exchange only within that bin. All original junction glyphs stay
fixed. Skip a line when the product of exact bin multinomial counts
exceeds 4,096. Retain singleton and capped lines. Use direct
multiset placement and independently enumerated bin permutations.

Fit word-pair attestation on all admitted lines outside the query's
physical fold, with no cross-line pairs. Give an ordered adjacent
pair (a,b) weight 1+I(a,b) in DIRECTED, where I records whether it
was seen in fitting. Give it 1+[I(a,b)+I(b,a)]/2 in UNDIRECTED.
This is the arithmetic symmetrization of the same directed weights.
Multiply adjacent weights and normalize over all permitted orders.
UNIFORM gives each order equal mass. The three laws have the same
word inventory, local junctions, positional lengths and edge words.

Require 30 mutable lines in eight physical groups and at least 15
lines in six groups where at least one off-fold weight product
varies across candidates. Establish both gates in each view before
aggregate scoring. Failure yields UNASSESSABLE_LINE_ORDER_SUPPORT.
Score all mutable lines if supported. Use equal physical-group
mean log₂ gains per line and 2,000 paired draws, seeds 1264000/1.
An adjacency model wins only if it beats both rivals by more than
.05 bits per line with both lower ranges above zero in both views.
Use the corresponding reverse comparisons for a UNIFORM win.
Otherwise UNRESOLVED. No fitting adjustment or subset rescue.

The conditional ranking supplies the actual line vocabulary and
grouped word boundaries. It does not model their production, and
correlations with layout or composition can also affect order.
No claim about physical writing direction, language or syntax.
Qualify exact multiset counts, frozen anchors and junctions,
fold isolation, normalization and real receipt serialization.
Forecast under 45 seconds and 16 MiB per phase, caps 300 seconds
and 16 MiB output. Preserve partials and retire unused passes.
