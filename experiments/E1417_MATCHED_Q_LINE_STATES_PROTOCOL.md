_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1417 — Do later q openings share a line state at matched marginals?

Cycle 69 block 2. Select a latent line state after E1416's observed
early cues failed to improve the forecast. A persistent state can
couple later q openings without either early y cue revealing it.
An alternating state couples successive slots in the opposite
direction. Independent redraw leaves each slot separate. E1337
tested the lifetime of a word-reuse rate. E1143 and E1180 tested
broader profiles. Here the three laws have exactly the same
individual q probabilities and differ only in their joint law.
Park additional first-word cues and acquisition.

Rebuild E1416's exact TRAIN targets and verify its phase-specific
numeric identities. Fit its BASE q probability p for each supplied
previous terminal glyph, target length and half-position, using
only other folds. For a fixed sign use p±p(1−p)/2. SHARED chooses
one equiprobable sign per line. ALTERNATING chooses one starting
sign then reverses it at each consecutive scored slot. IID
chooses a sign separately at every slot, reducing exactly to p.
Keep the singleton and empty lines as identities. Score the
complete observed q vector. The other features are supplied
for all slots, so this is a conditional comparison and does not
generate word endings, lengths or boundaries.

Require 150 lines with at least two scored slots in 20 groups,
and 50 observed q targets on such lines in at least ten groups,
per witness. Gate jointly. Equal-physical-group bits per target,
2,000 paired resamples, seeds 1417000/1. SHARED_GAIN or
ALTERNATING_GAIN requires the named law to beat both rivals by
SMALL_SHARED_GAP requires both SHARED-minus-IID ranges inside
[−.005,.005]. Otherwise unresolved. Report exact mean q-count
variance changes descriptively. Use E1416's near-zero group rule.
No strength or population search.

Four exact E1165 frame passes and two sealed E1416 numeric
passes. E1404 source history and E1165/E1416 establish reuse.
Producer sums the two complete line probabilities. Auditor
updates exact sign odds after each emission. Check full small
normalization, identical marginals, fold isolation and tie
handling on owned examples. Cap phases at 90 seconds and 4 MiB
per archive. No raw, protected, image, annotation or external
access. Preserve partials and retire unused passes on failure.
