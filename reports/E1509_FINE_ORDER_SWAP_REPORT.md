# E1509 — frozen fine tables do not earn the conditional-order criterion

**UNRESOLVED, DIRECTION_UNRESOLVED, AUDIT_PASS.** Freezef224362763100e4cac2302f31728815fa8691f10.

## Plain-language explanation

**Question.** Once every word position's length and q/yflags are supplied, do
fine first/last signs predict how matched body words are ordered?
**Approach.** Pair body positions with the same length and q/yflags using a
fixed rule. Give all other words in their actual order, then compare the actual
and swapped orientations. q/y-only models give equal odds. Use the earlier
frozen fine table and its matched reversible version without refitting them.
**Finding.** Both fine models gain in ZL, but miss the registered margin there;
IT gains are uncertain. The joint primary fails. Neither direction wins.
**Limitations.** This limits these fixed conditional predictors, not every
possible fine-boundary mechanism. It does not erase E713's known fine ordering
observation or establish that q/y fully explains order. The tasks give extensive
information and their score is a composite, not a full-line probability.
**Next.** Park table/strength/subset variants. Consider a parameter-free word
identity ordering target after full fine endpoints and lengths are supplied,
if prior-work and finite-support checks justify it.

## Registered results

Equal-group COMPOSITE binary bits per ORIGINAL tail word; paired95% ranges:

|Contrast|ZL_EVA|IT_EVA|
|---|---:|---:|
|Fine directed − q/y-only control|.009020 [.001121,.016858]|.000377 [−.021565,.014329]|
|Fine reversible − q/y-only control|.009134 [.004394,.015107]|.003321 [−.001098,.007661]|
|Fine directed − reversible|−.000114 [−.005449,.005007]|−.002943 [−.022994,.009751]|

Primary required BOTH fine laws to exceed.01 with positive lower95% in BOTH
views. No secondary or pooled mean replaces that failure. Historical reading
direction is not the direction of a statistical-model score contrast.

All682/1575lines,5,000/12,676tailwords and43/45groups retained, including unpaired
and deterministic cases. Selected611/1686pairs across38/42groups; nondegenerate
526/1454, fine-variable427/1241. Support100pairs/20groups passed both. Pairing
uses only supplied length/qy metadata and stays invariant under each swap.
Both SCORED endpoint words and every position's q/yflags/lengths are fixed.
Word bags and current C are unchanged. Other word identities/order are GIVEN
for each binary task. Identical words are one observable arrangement, probability1.

## Verification, source identity and evidential limits

Producer5.04s/auditor3.28s, fullresult maxdelta4.21e-11 below prospectively frozen
1e-8. Independent full-edge products agree with affected-edge updates; overlapping
junctions at adjacent swaps counted once. Classmixtures integrated BEFORE the
two-arrangement normalizer. All hashes/identities/integer counts exact.

Six new TRAIN/configuration passes closed. Two original E1165frames and one
corresponding OWNED E1485container perphase. No annotation/protected/raw/image/
sourcepage/external read. Original count/class digests and word-law initial
marginals checked against saved fits; classsupport and original priors retained.
No table/endpoint fit, strength choice or query class. E1485's original latefreeze
failure and failed wholeword/generator tests remain unchanged; these numeric
tables were explicitly reused as fixed exploratory configurations for a new task.

An invented fixture initially omitted its first-word glyph from its declared
glyph count; validation caught this before input. Original fixture code/failure
preserved; corrected before qualification and commit. No native failure/retry.

E713 measured fine information under different references, with different
representations/populations. This new negative predictive result cannot decide
that its observation disappears under these stronger givens. No public novelty,
language, meaning, historical mechanism or intermediate breakthrough is certified.
