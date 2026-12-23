# E741 — Paired TRAIN drawing-gap comparison is not ready

16 October2026. **R1 FAIL; R2 FAIL. Planned effect comparison NOT_READY/NOT_RUN.**
The fixed support policy is closed without a threshold, row or witness rescue.

## Plain-language explanation

**Question.** Could we compare how neighboring writing behaves across drawing
interruptions versus inside ordinary lines, using only our existing training data?

**Approach.** Preserve drawing markers instead of treating them as ordinary spaces.
Require both typed witnesses to agree on the word sequence and marker layout,
keep uncertainty exclusions, and count usable gaps and same-page comparison lines.
We set the minimum support before counting. We did not calculate the proposed
symbol relationship or any language score.

**Finding.** There are20 paired eligible gaps across11 physical leaf groups. Only
one gap has a suitable paired ordinary line on its own page. We required at
least30 events across5 groups for both the overall and controlled comparison,
so neither readiness gate passes.

**Significance and limits.** This prevents a poorly supported comparison from
being presented as evidence about language or drawing effects. It does not show
that drawing interruptions have no effect, or that the transcriptions or the new
corridor study are wrong. Typed agreement is also not proof of physical word
boundaries. No letters or meanings were decoded.

**Next step.** Keep the negative readiness result and leave the effect untested.
Seek a distinct physical or documentary clue with adequate support. Do not loosen
this policy to manufacture a comparison from the same observations.

## Fixed cohort and preservation

All5464 source rows are the previously exposed E719 TRAIN records. Each row's
physical-group split is checked before body access. Source witnesses remain
separate. The new cohort permits only the drawing-interruption flag among the
old line exclusions; it does not alter E030's strict cohort or any E712/E713
reference/result. Other uncertainty, linked-fragment, nonprose and unapproved
comment exclusions remain. The literal `<->` markers and their raw text offsets
are retained, with every token mapped to original typed character indices.
Those indices are source-text positions, not manuscript image coordinates.

Flattened tokens exactly reproduce the old strict-token projection. Both
adjacent corridors need at least3 tokens for a gap event. Ordinary-line controls
need at least6 tokens and the same page. Primary pairing requires exact locus,
page/group, role/locator, paragraph flags and corridor token lists. No approximate
alignment, uncertainty repair or external geometry is used.

| Source-row disposition | ZL | IT |
|---|---:|---:|
|Admitted|768|1793|
|Not prose|955|786|
|Old exclusions retained|1088|68|
|Unapproved inline annotation|6|0|

The2817 exact-locus unions comprise468 exact paired rows,275 word-sequence
disagreements,17 paragraph disagreements,5 marker-layout disagreements,
170 missing-witness loci and1882 unready paired loci. There are312 paired
ordinary candidate loci, but their existence elsewhere cannot substitute for
the failed same-page requirement. The20 gap events and one supported event are
support counts, not measured effect sizes, power estimates or semantic evidence.

## Scientific verification

All17 scientific fixtures pass, including metadata-first protected-body traps,
literal marker/token offsets, uncertainty refusals, multiple/short corridors,
witness disagreements and exact30-event/5-group threshold boundaries.

The independent audit imports no producer parser helpers. It reconstructs raw
tag masks and character-index projections, then independently reproduces all5464
row dispositions,2817 pairs, gap/control links and both failed gates. It checks
390 admitted marker spans and113910 retained source-character indices. Input,
code and outputs were frozen by stage. The new exposure receipt records TRAIN
reuse and zero validation/test body reads; old split/tokenization logs remain
unchanged. No token-length averages, endpoint counts, MI, permutation, language
fit or translation metric was calculated. Both storage guards close cleanly.

[Protocol](../experiments/E741_TRAIN_GRAPHIC_GAP_SUPPORT_PROTOCOL.md) ·
[Summary](../results/E741/v1/summary.json) ·
Independent audit.
