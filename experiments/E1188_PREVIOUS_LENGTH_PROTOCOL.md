# E1188 — Does the previous word’s length carry across its boundary?

Cycle 24 block 3. Registered before implementation and input access.

## Candidate decision

The shelf resets the age at every word boundary. At the start of a word, its
only within-line memory is the preceding final glyph. Given the current glyph
history and age, stopping should not need the length of the preceding word.
Select a direct test of a length-dependent stopping rule. Defer depletion until
there is a specified inventory and replenishment rule. Close further variants of
the E1187 terminal-role fit. Test ordinary interior words here.

E017, E107 and E128 give lengths to boundary classifiers and test neighboring
glyph features. E1107 gives lengths and predicts an initial glyph, including a
comparison using a more distant final glyph. E1159 and E1176 test specific whole
word memory laws. E1145 tests a simulated wrapping explanation for first-word
length. E1182 tests current age, E1187 tests current position, and E713 tests
fine boundary order. These are distinct from predicting current length using a
paid length from one or two words back. No claim of external novelty.

## Comparison

Use only the two E1182 E1165 derived TRAIN frames, same units and full-line
exclusions, with one producer and one auditor pass per frame. The history index
did not identify either hash. Manually reconcile E1165 and the closed E1182,
E1183 and E1187 passes. No external inventory, f2/f7, other TRAIN, protected
text, images or raw source. The two witnesses remain separate.

Use the off-fold E1182 glyph and monotone hazard model as common base, fit on
all its eligible tail events. Each comparison predicts glyphs and stop bits in
words four through penultimate. Earlier words have already been paid or given;
their lengths and the last boundary glyph are available causally. Each line's
word count is supplied to exclude its final word. Keep all selected events and
stop at age 65 as in E1182. Supply no actual target length. Use the same fitting
events for the three corrections. GLOBAL applies one stop-logit offset. NEAR
uses separate offsets when the previous word's length is at most four or above
four. FAR uses the same split on the second-previous word, giving the same model
capacity and a check against a less local length signal. Four is a frozen small
integer split on glyph-unit length, with no fitted threshold. Estimate each
offset with the E1187 Bernoulli objective and penalty `delta²/4`.

For each held-out view require 600 target glyph events, with at least ten each
in 20 physical groups, where the fitting cell and current age bin have at least
five visits in each length class of both NEAR and FAR. If either gate fails,
keep readiness only. Otherwise score all selected events. The primary outcome
requires NEAR minus GLOBAL and NEAR minus FAR each to exceed .005 bits per unit
with lower paired-bootstrap bound above zero in both witnesses. Use 2,000 draws
with seed `1188000 + view_index`, equal group weights and fixed-fit predictions.
Retain signed group effects, pooled effects, unscored line identities and the
FAR versus GLOBAL diagnostic. No alternative split or threshold after results.

A pass would support this specific adjacent carry feature over reset and a
matched earlier-length feature. It would leave shared layout, local content,
or scribal state as alternative reasons for the association. A miss lowers
priority for this predictor with its exact split, inputs and baseline. It does
not establish independence or a historical mechanism. The audit independently
recovers lengths by word-span boundaries, uses the alternate hazard fitting and
log-probability routines and replays all paired draws. Test lag indexing,
first/last exclusion, and agreement on invented role-dependent evidence before
source access. Forecast under one minute and 16 MiB, with caps of 600 s and
128 MiB per phase. Preserve partials and close every consumed or retired pass.
