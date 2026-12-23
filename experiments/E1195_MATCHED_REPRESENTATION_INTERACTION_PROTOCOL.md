# E1195 — Does the interior interaction depend on compound grouping?

Cycle 25 block 5. Registered before implementation and new TRAIN reads.

E1194 transported the E1193 interior effect to reused validation. A different
explanation is that this effect depends on grouping specific EVA strings into
units. Compare the original compound representation with literal EVA on a
matched set of target positions. E008 shows that grouping changes some length
results. E014 concerns historical abbreviation placement. E263/E329 address
different candidate representations and predictions. E1195 tests a conditional
glyph-pair effect while holding target positions and output alphabet fixed.
Do not reopen reused VAL or add a new physical or historical source.

Use the exact two E1165-derived TRAIN frames, E1193 whole-line eligibility,
exclusions and physical folds. One producer and auditor pass per witness.
History lookups missed the bounded index. Manual review establishes prior
E1165, E1182 and E1193 exposures and closed passes. No other source or role.
Do not change spaces or silently merge the separate witnesses.

Let U be the set of single-codepoint units in the compound alphabet that never
appear inside a compound of length greater than one. Fix U from the declared
alphabet alone. For each known tail word independently score only positions
whose observed target and two preceding symbols all belong to U. Require an
identical set of targets in both representations, by within-word codepoint
offset, before score. Use no word starts or true first word.

Fit separately within each representation on all eligible word-interior
triples from other physical folds, keeping the complete representation's
declared alphabet. Apply the same half-count and E1192 separable fit versus
the normalized full joint table. At scoring, condition both laws on the next
glyph belonging to U by renormalizing over U. This gives equal observable
targets even where neighboring parts of a word are grouped differently. It
does not predict other glyphs, length, spaces or selection. Preserve identities
and support. Require 600 matched events and 20 groups with at least ten events
per witness, or keep only readiness.

Primary endpoint FULL minus SEPARABLE bits per matched event, equal physical
group weights, 2,000 paired draws and seeds 1195000 plus view index, identical
draws for both representations. Require mean >.005 and lower bound >0 in all
four witness/representation combinations for `ROBUST_ON_MATCHED_SUPPORT`.
Otherwise report a miss without choosing a favorable representation or subset.
Keep nonmatched and unscored identities. This tests compound-grouping
robustness on the shared event support. It does not prove unit identities or
robustness to other segmentation choices.

Qualify exact target alignment, a word mixing stable and compound symbols,
conditional row normalization, fold integrity and no fallback after failure.
Audit alternate replay, tensor scaling and all line/group/bootstrap scores.
Forecast under one minute and 16 MiB output. Cap each phase at 600 seconds and
128 MiB. Preserve partials and close all passes without retries or retuning.
