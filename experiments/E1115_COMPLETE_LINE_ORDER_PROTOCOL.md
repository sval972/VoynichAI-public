# E1115 — Whole-line inventory, length smoothness and lexical affinity

Prospective26October2026. New strict TRAIN ordering question; no old word-copy,
within-line repetition, q/y or protected/source scope reopened.

## Decision and distinct predictions

Are complete neighboring lines ordered with a lexical affinity that a fixed
inventory/line-length law misses? E182 fixes page counts and ignores order.
E188 permutes words within/between lines and tests within-line repetition,
explicitly excluding cross-line pairs. E340/E346 edit a previous word;
E996 tests character-memory shape constraints, not copying complete lines.
E1108 tests cross-line q/y transport, not content recurrence. Authored-report
searches for adjacent/consecutive/between-line/line-order show no matching native
test; this is not a global literature novelty claim. No new external reading.

Three fully normalized conditional laws over the same labeled-line orders:
INVENTORY is uniform; LENGTH weights an order by2^(-D), D=sum of absolute
word-count differences over its three internal neighboring-line edges;
WORD_STATE weights by2^(S-D), where S=sum over those edges of number of distinct
exact unit-word types shared by the two lines. Thus a shared type doubles order
weight and one extra word-count discrepancy halves it. Fixed coefficients,
no fitted/selected vocabulary, lag, threshold, similarity or dictionary.

LENGTH is an explicit compact layout-count competitor. WORD_STATE adds a finite
line-to-line lexical affinity: a conditional persistent-content/copying candidate.
It is not a complete text generator or a historical copying implementation.
Topic, grammar, copying and transcription can share this prediction; positive
evidence only constrains the specified inventory/length laws. Reversal leaves
S and D invariant, so no writing direction/causal time inference is possible.

## Population, supplied information and blocking

Use unchanged E030 strict native TRAIN ZL/IT EVA/STA. Reuse E1108's frozen
boundary_eligibility metadata solely for numeric n→n+1 same-page/source/group,
increasing source-offset, no marked paragraph break admission. Independently
rebuild it in audit. No missing/ineligible line bridge, composite inference,
cross-page or cross-block edge. Preserve paragraph flags as uncertain annotations.

For each page, form maximal chains of these admitted edges. In increasing
numeric-locus order, take disjoint chunks of four lines from each chain's start.
Keep all leftover line identities/reasons. Four permits exact enumeration of
at most24orders and a three-edge dependency, rather than a distance sweep.
Geometry-only feasibility before registration found19ZLblocks/12groups and
251ITblocks/38groups; logs/line_order_preparation/geometry.txt. No word-affinity
or length-order scores were inspected for selection.

Keep a line at its original block position if it has paragraph_start or
paragraph_end true; permute all remaining labeled lines. All complete words,
within-line order, first/last roles, words per line and within-line q/y transitions
are retained. Original numeric positions/paragraph-role slots, four-line block
membership and all four complete line inventories are supplied, not predicted.
The law predicts only which line occupies each free slot; it does not predict
the words, line breaks, page content or interpretation. Layout geometry in pixels
is unknown. LENGTH only accounts for adjacent word-count smoothness, not all
possible physical layout explanations.

Exact type identity is a tuple of unmodified units. Include first/last words,
all lengths and duplicate occurrences; shared-type S counts a type once per
line pair. Do not merge witnesses, decode/re-encode STA or pool independent
evidence across equivalent alphabets. Identical-content lines remain distinct
labeled items; all paths and identical scores remain, never deduplicate orders.

## Readiness and frozen empirical decision

Before evaluating gains require>=10eligible blocks/5physical groups in every
view, and>=5blocks/3groups where S varies among admissible orders. Keep all
constant/deterministic blocks in subsequent score denominators; report their
counts, all groups and max share. Fail any gate => UNASSESSABLE_SUPPORT, no
gain/conditional-tail evaluation and no weaker block or paragraph policy.

For every order save exact S,D, three normalized rational probabilities and
block original identity. Exact normalization is finite summation, not sampled.
Score observed original order under all three laws. Primary gain WORD_STATE
over LENGTH, bits per line = log2(P_WORD_STATE/P_LENGTH)/4. Average blocks within
physical group, then weight groups equally. Require equal-group gain>.01 and
2.5%whole-group bootstrap lower bound>0 in all4views.2000resamples via
random.Random(1115), reset perview, fixed block scores/no refit. Show pooled gain
and every group including negatives. Secondary: LENGTHoverINVENTORY descriptive,
not a replacement primary. If primary passes => WORD_AFFINITY_SUPPORTED;
otherwise COMPLETE_CRITERION_NOT_MET, not acceptance of line independence.

Also show observed S versus exact LENGTH-expected S in total and per group,
plus original WORD_STATE expected S. This diagnostic cannot replace failed gain.
All ranges are adaptive TRAIN resampling summaries, not calibrated discovery
probabilities or confirmation on unseen folios. No source/VAL/FINAL/providerTEST
input, new physical reading or native unit/word correction.

## Qualification, independent audit and bounded execution

Register inputs/protocol before analysis code. Scientific fixtures: exact order
enumeration/normalization; duplicate-content labeled lines; paragraph-fixed
positions; reversal symmetry; length-only and lexical-affinity controlled cases;
deterministic/constant blocks; correct shared types with duplicate words;
disjoint chunking/leftovers/missing gaps/source-group refusal; equal-group/pooled
weighting and deterministic bootstrap. Reuse E1108 adjacency qualifications.
Freeze code/tests before native outcomes. Independent audit reconstructs original
sources/chains/blocks, counts S by direct word comparisons rather than producer
set-intersection code, enumerates every admissible order/weight/rational density,
all group/bootstrap/diagnostic outcomes. No production analysis imports.

CPU expected<30s/phase, cap600s/32MiB compact ledgers. Checkpoint per view; no
restart on timeout or changed seeds/caps. Preserve any qualification/analysis
failure additively. No network/install/GPU/Azure/contact/publication/reset. Report
plain-language findings/limitations, update records/local commit, then continue
the six-block research horizon while actual account allowance permits.
