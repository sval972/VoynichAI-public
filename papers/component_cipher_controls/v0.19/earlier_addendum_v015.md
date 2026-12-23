_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Known units, word sequences and hidden keys: separating compatibility from recovery

Internal methods addendum, v0.15 — 16 October 2026. Retrospective synthesis of
completed experiments. Unsubmitted and unpublished; no established Voynich
language, sounds, words, meanings or actual key. No novelty claim.

## Abstract

A grammar may accept a written string without identifying its intended reading.
We examine that distinction using a fixed source-derived lexical joining relation
and exposed Sanskrit annotations whose historical accuracy is uncertain. With
word sequences supplied, the relation admits 147 (C1212) of 466 (C1211)
changed blocks. Removing the sequence constraint introduces alternative word
analyses and admits more fixed mutated strings. Under the larger vocabulary
oracle, 163 (C1226) of 207 (C1213) previously compatible
blocks have alternative word sequences. A separate hidden-key control stops at
its state cap before visiting any child; the correct starting edge was already
retained. These results distinguish annotation consistency, conditional inverse
ambiguity and search insufficiency. They provide no manuscript decipherment or
historical language accuracy estimate.

## Scope and relation to earlier work

This edition adds a source-rule and oracle analysis to the earlier controlled
recovery synthesis. The [unchanged earlier addendum](earlier_addendum_v014.md)
retains its successful constructed recovery, wrong-key preferences, spacing
ambiguity and future-prediction results. The [original edition](../v0.14/manuscript.md)
remains intact. The [extended claim table](claim_table.md) links displayed counts
to frozen results; inherited claim definitions and displays are unchanged.

Huet's finite lexical analysis supplies relevant primary methods context, read
in a version-qualified author prepublication copy. Our exact relation is a
restricted implementation, not the full Sanskrit Heritage analyzer. The joining
inventory comes from a pinned Vidyut source port; the original Rust runtime and
complete splitter/morphology were not executed. These are existing methods and
source-derived components, not novel algorithms claimed here.
[Exact-method review](../../../reports/LR102_EXACT_JUNCTION_METHODS_REPORT.md),
[source admission](../../../reports/E728_PINNED_RULE_SOURCE_REPORT.md),
[mapping/port qualification](../../../reports/E730_SOURCE_RULE_COMPILER_REPORT.md).

## Supplied units and lexical relation

The restricted literal mapping contains 50 (C1205) selected sound keys and
2 (C1206) marker keys. Its 1,468 (C1207) ordered joining rules preserve source
branches and documented limits. Transcription codepoints are not assumed to be
Voynich signs or phonemes. Components are mapped separately without silently
normalizing unsupported characters or merging source witnesses.

For a lexical word z, incoming prefix p and a rule u|v→w, require
z=p+m+u with disjoint consumed prefix/suffix. Emit m+w and carry v as the next
word's incoming prefix. Optional identity is retained. A completely consumed
nonempty incoming-prefix word may emit nothing by identity, with a strictly
increasing state rank. Final acceptance requires no pending prefix. The relation
does not apply cascading rewrites or supply missing morphology.

With known unit values, inverse states contain a stream position and pending
prefix. Labelled paths count word/rule derivations. They are not distinct
meanings or necessarily distinct word sequences. The larger type oracle has
2,257 (C1218) word types from exposed TRAIN annotations, including the original
types. It is transductive coverage assistance, not an independent dictionary.
It withholds source order, multiplicity and word count from inverse search.

## Annotation consistency precedes accuracy claims

The conservative complete-unflagged readiness gate yields
29 (C1208) ready identity blocks and
0 (C1209) ready changed blocks. That historical-accuracy-style
comparison was not run. A separately declared consistency study preserves
reconstruction flags and source-layer mismatch strata instead. All admitted
changed cases have at least one reconstruction-key-bearing annotation; exact
flag semantics and historical correctness remain unresolved.

Among 526 (C1210) ready blocks, the supplied-sequence relation admits
207 (C1213) recorded written streams. Of the changed cases,
319 (C1214) fail a necessary protected-run condition. This condition belongs
to the fixed source relation and may protect word endings lacking a rule. It
does not prove internal corruption or reject all possible joining systems.
There are 5 (C1229) actual streams with multiple labelled analyses
even when the source word sequence is supplied.

The frozen negative changes the first sound unit. Protected-prefix checks alone
reject it in 524 (C1215) ready cases, including
146 (C1216) of the compatible changed cases. This explains why a
clean negative contrast cannot be read as strong linguistic selectivity.
[Consistency](../../../reports/E732_FIXED_RULE_ANNOTATION_CONSISTENCY_REPORT.md),
[frozen invariant diagnosis](../../../reports/E733_FROZEN_JUNCTION_INVARIANTS_REPORT.md).

## Removing the supplied sequence changes what compatibility means

The following comparisons use the same ready-block population, known sound units,
joining rules, literal written targets and fixed first-sound mutations. The
same-case/result joins are independently checked. Only the allowed lexical
sequence information changes.

| Supplied information | Recorded streams admitted | Mutated streams admitted |
|---|---:|---:|
| Original word sequence |207 (C1213)|0 (C1217)|
| Unordered local word types |208 (C1219)|2 (C1220)|
| Unordered exposed TRAIN word types |247 (C1224)|47 (C1225)|


*The plot counts admissions, not translation accuracy or false-positive rates.
The source word annotations are uncertain. Mutations are fixed controls rather
than certified meaningless strings. The key and unit values are known here.*

The local type oracle creates alternative sequences in
5 (C1221) previously compatible blocks and leaves
202 (C1223) source sequences unique relative to that oracle.
It newly admits 1 (C1222) formerly incompatible recorded stream.
The exposed TRAIN oracle leaves 44 (C1228) source sequences unique
and newly admits 40 (C1227) previously incompatible streams. A
successful new alternative does not repair or verify the original annotation.
All ambiguity remains visible; no first returned analysis is promoted to truth.
[Inverse oracle control](../../../reports/E734_INVERSE_LEXICAL_ORACLE_REPORT.md).

## Hidden-key control: a search limit, not a no-solution result

One preregistered artificial control renames a known 40 (C1230)-unit
stream to 21 (C1231) anonymous labels. The solver is still supplied
with language, unit inventory, joining rules and transductive vocabulary. It
receives no reference map or source word sequence. Unobserved plaintext units
are not recovered key variables. The unknown outputs were frozen before truth
comparison; this is a program input boundary, not researcher blindness.

With the map supplied, the same algorithm returns 1 (C1232) exact visible key
and 1 (C1233) labelled analysis. With assignments hidden, it retains
10,000 (C1234) states and 10,222 (C1235) edges, fully expands
0 (C1236) states and returns 0 (C1237) accepted keys as a
lower bound. Exact solution counts are NULL. The known-map control establishes
feasibility, so an unfinished unknown search cannot reject that model family.

The fixed-output diagnosis finds 11,045 (C1238) matching first-layer labelled
edges representing 10,778 (C1239) distinct children. Of these,
9,999 (C1240) children were retained. There is
1 (C1241) posthoc reference-consistent first edge, and
1 (C1242) known successful first edge was already retained at
zero-based ordinal 6,014 (C1243). The implementation batches successor
generation before descending; its root batch consumed the state budget.
This identifies an implementation/resource bottleneck. It does not demonstrate
that a streaming search, larger budget or alternative traversal would recover
the true key or establish uniqueness. None was run on this closed case.
[Hidden-key control](../../../reports/E735_UNKNOWN_VISIBLE_KEY_REPORT.md),
[root diagnostic](../../../reports/E736_FROZEN_ROOT_DIAGNOSTIC_REPORT.md).

## Separate prediction and physical-evidence checks

Earlier forward forecasting on 356 (C1244) supplied targets contains
32 (C1245) actual changes, of which the context model predicts
0 (C1246) correctly. Identity scores 324 (C1247)
correct overall, versus 320 (C1248) for context. These are a
different population/task; they cannot be combined with compatibility counts
into one accuracy number. [Forward control](../../../reports/E725_END_REWRITE_FORECAST_REPORT.md).

A distinct native support census finds 20 (C1249) paired drawing-gap events
across 11 (C1250) physical groups, but only 1 (C1251) has an eligible
same-page ordinary control. Its predeclared readiness fails and no endpoint
effect is measured. This preserves a physical-layout question rather than
answering it through selected rows. External corridor-study code starts from
supplied geometry; its transcription-unit counts do not independently discover
glyphs. [Support](../../../reports/E741_TRAIN_GRAPHIC_GAP_SUPPORT_REPORT.md),
[static source scope](../../../reports/E740_CORRIDOR_STATIC_METHODS_REPORT.md).

## Plain-language explanation

**Question.** Does finding words that fit a set of writing rules mean we have
found the intended words?

**Approach.** We gradually remove help from a controlled known-language task:
first supply the word sequence, then only possible word types, then hide the
letter mapping. We keep wrong, ambiguous and unfinished results separate.

**Finding.** Less help can produce more possible readings, including more
accepted mutations. Some tests that look selective are mostly detecting an
unchanged beginning. The hidden-key run fails to finish its first search layer,
even though it has already retained the true starting edge.

**Significance and limits.** These experiments show why “a reading fits” is weaker
than “this is the intended reading.” They qualify tools and expose misleading
success measures. They do not identify Voynich's language, alphabet or meaning,
and they do not measure a percentage deciphered.

**Next step.** Require independent evidence for physical units or image/text
anchors and preserve alternatives. A future search method needs a fresh fixed
control, explicit resource accounting and recovery checks; an eventual manuscript
reading must predict unused material. These closed experiments are not being
repeated until one gives a preferred answer.

## Reproducibility and publication limits

The [retrospective protocol](../../../experiments/E742_INTERNAL_V015_ORACLE_SYNTHESIS_PROTOCOL.md)
and new ledger bind every new empirical
display to its source selector, original context and frozen hash. The audit checks
selected inputs, exact inheritance, arithmetic and common-population joins, plot
points and local links. It does not freshly audit the entire historical archive.

All failures, censors, uncertain source versions and additive correctness repairs
remain available. These are extensively reused development data; there is no new
protected native evaluation. No unreviewed text normalization, source merge or
language preference is adopted. Original Rust parity, full morphology, independent
physical annotation truth, novelty, redistribution rights, human authorship and
external scholarly review remain unresolved. No paper has been submitted or
published, and no researcher has been contacted.
