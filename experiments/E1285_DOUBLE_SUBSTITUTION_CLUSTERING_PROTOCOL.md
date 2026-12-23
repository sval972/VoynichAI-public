# E1285 — Do two substitutions fall next to each other?

4 November 2026. Cycle 42 block 5 decision and protocol.

Select a test of clustered changes on adjacent equal-length
words with exactly two different glyphs. A local two-glyph
rewrite predicts an excess of adjacent changes over the
stopped-word model. A distributed change mechanism can favor
separated changes, while BASE already incorporates ordinary
glyph dependencies. E1284 tests the location of one change
and cannot address whether two positions interact. E022
examines neighbor similarity. E1159 mixes single edits
with a word generator. Park a first-versus-last tilt search
and new copy-rate models.

Use the exact E1165 EVA TRAIN frames and phase-specific
E1193/E1198 fits. Four frame and eight numeric passes. The
hash lookups miss bounded coverage. Reconcile E1182, E1193,
E1198 and E1284. Verify admitted line identities and event
hashes against the E1198 archive. Preserve witnesses, groups,
folds, exclusion dispositions, and whole words. No raw,
protected, external or image input or new fit.

Use each adjacent within-line pair of equal grouped length
at least three and Hamming distance exactly two. The actual
preceding word supplies the donor and boundary context.
Normalize the E1210 stopped-word law over all two-position
substitutions and all nonidentical replacement glyphs from
the frozen alphabet. BASE is the resulting conditional law.
CLUSTER doubles the weights for adjacent changed positions.
SPREAD doubles the weights for nonadjacent changed positions.
Normalize each over the same alternatives. This controls
the opportunity count and the baseline's glyph, position and
stopping preferences. It does not measure how often pairs
occur or identify one word as the source of the other.

Require 100 eligible cases across 15 groups and at least 20
observed cases in eight groups for each distance category in
both witnesses, before probabilities. If unsupported record
UNASSESSABLE_CLUSTERING_SUPPORT and no scores. Otherwise
compare equal-group bits per case, 2,000 paired group draws
and seeds 1285000/1285001. A law wins if it beats both rivals
by over .02 bits with positive lower ranges in both views.
Otherwise UNRESOLVED. Report all contrasts and descriptive
observed/expected contiguous counts. No new tilts or subsets
selected after scores.

For disjoint local factor ranges the producer multiplies
the two independent replacement ratios exactly. For other
position pairs it sums the joint alternatives. The auditor
uses full stopped-word factors for every position pair.
Verify both with an exhaustive scalar oracle on owned data,
including ages, ends, distance-two interactions, support and
receipt shapes. Run actual metadata preflights before freeze.
Expected under 60 seconds and 32 MiB per phase, caps 300
seconds and 32 MiB. Preserve partials and retire unused passes.
Conditioning and related adaptive TRAIN witnesses limit any
production, language or reading inference.
