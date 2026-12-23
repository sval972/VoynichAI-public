# E1299 — Do two-glyph variants add prediction beyond single changes?

4 November 2026. Cycle 45 block 4 decision and prospective protocol.

Select the incremental value of two substitutions. E1291's
one- or two-glyph variants improve prediction over exact reuse,
but either distance alone could account for the result.
A narrow one-change family predicts little gain from adding
two-change words. A broader family predicts extra gain under
the same donors and maximum boost. E1285 tests clustering
given two changes within adjacent pairs, E1286 tests raw
incidence at short lags, and E1298 tests particular single
changes. None measures the gain over all single substitutions.
Preserve those closures. Park further edge and locality tests.

Use exact E1165 derived EVA TRAIN frames and corresponding
E1190, E1193 and E1198 archives, one pass per file and phase.
Four frame and twelve archive passes. Reconcile bounded history
through E1182, E1286, E1290 and E1291. Reproduce E1290 support
and exact line/event identities. Reproduce E1291's BOTH minus
EXACT mean and pooled estimate within 1e-12 by phase and view.
No raw, new fit, protected, image or external input.

For each E1290 target and earlier-page donor pool use the same
length, previous terminal glyph and stopped spelling law.
Let h0, h1 and h2 be donor fractions at distances zero, one
and two. EXACT, ONE, TWO and BOTH multiply BASE by 1+h0,
1+h0+h1, 1+h0+h2 and 1+h0+h1+h2 respectively. Normalize over
every word of the supplied length. Each donor can contribute
at most once. Keep all targets and the same maximum multiplier.

Require at least 100 targets in 12 groups and 20 targets
with each of distances zero, one and two across at least eight
groups per category, in both views. Otherwise preserve support
without scoring. Compare BOTH minus ONE with equal-group
bits per target and 2,000 paired draws, seeds 1299000/1299001.
If both means exceed .01 and both lower bounds exceed zero,
record TWO_CHANGES_ADD. Opposite signs give TWO_CHANGES_HURT.
Both ranges inside ±.01 yield WITHIN_SINGLE_CHANGE_MARGIN.
Otherwise UNRESOLVED. Report the remaining pairwise contrasts
descriptively. No post-score subsets or alternative weights.

Reuse E1286 forward/backward mismatch probabilities. Producer
weights distinct types and auditor scores labeled occurrences.
Verify exact small-alphabet normalization and preserved pooled
law on owned data. Forecast under one minute per phase, hard
caps 300 seconds and 32 MiB. Preserve partials and retire unused
passes. This conditional contrast does not determine how many
edits a historical writer made or establish a language.
