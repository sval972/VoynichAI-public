_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E735 — Hidden visible-key control with a lexical junction grammar

16 October 2026. Registered single-case experiment; completed and closed at its
original caps. **SEARCH_INSUFFICIENT. No native key, language or translation.**

## Plain-language explanation

**Question.** Can a tool recover an alphabet mapping when spaces and some sound
changes also have to be worked out? This is harder than predicting the next
character: a useful decipherment needs consistent letter assignments and readable
word sequences, rather than merely plausible statistics.

**Approach.** We took one already exposed Sanskrit training passage, renamed its
sound units to anonymous labels, and withheld the mapping from the search program.
We gave it very strong help: the correct sound alphabet, a fixed source-derived
set of joining rules, and a vocabulary that includes the original word types.
This is a controlled test of software, not a proposed reading of Voynich.

**Finding.** With the correct mapping supplied, the tool finds exactly one
analysis. With the mapping hidden, it reaches its 10,000-state limit while
building the first layer of possibilities. It never finishes expanding that
layer or visits a child state. It therefore finds no complete key. An independent
audit verifies the saved work and the stopping decision.

**Significance and limits.** This exposes a practical search bottleneck even
under generous assumptions. It does not show that no key exists: the supplied-key
control proves the reference key works. It does not reject Sanskrit, substitution,
or the grammar as general hypotheses. Those assumptions have not been established
for Voynich, and this case alone cannot establish general recovery performance.

**Next step.** Diagnose the already frozen first-layer branching without trying
another key search on this case. Then decide which independent constraints or
different evidence would make a future search informative. More runtime alone is
not the registered next step.

## Fixed design and input boundary

The first eligible case under the preregistered ordering was case0/block46:
40 sound units, 21 distinct visible labels, and one known-map E734 global-oracle
analysis. The alphabet has52 units; its31 unobserved units are not recovered key
variables. The selected source annotations include reconstruction uncertainty.
The artificial cipher is nevertheless defined over an exact known literal stream.

The vocabulary comprises2257 exposed TRAIN word types; their order, counts and
source word sequence are withheld from graph search. The1468 compact source
rules plus optional identity are unchanged from E732/E734. The vocabulary is
transductive and contains the source word types, rather than an independent
dictionary. Known language, sound segmentation and grammar are strong oracles.

hash receipt. It does not load reference plaintext, key or source annotations.
The known arm intentionally receives the key. This is a reviewed program data
boundary, not OS isolation or researcher blindness. Unknown outputs were frozen
before reference comparison; all outputs and the complete explored frontier
remain available.

## Results

| Arm | States | Edges | Fully expanded states | Complete visible keys | Labelled analyses | Status |
|---|---:|---:|---:|---:|---:|---|
| Supplied correct map |17|17|17|1 exact|1 exact|EXACT|
| Hidden map |10000|10222|0|0 lower bound|0 lower bound|STATE_CAP|

The hidden arm has9999 children pending plus the unfinished root. Its exact
solution counts are NULL. No full candidate was returned, so reference-key
recovery and at-least-one-key predictions were not achieved within the cap.
P0 scientific correctness passes; these performance failures are preserved.

The traversal expands a node's candidate list before descending to its children.
Although child visits are ordered depth first and longer emissions first, that
ordering cannot help before the root's candidate enumeration completes. Thus this
run measures the fixed implementation and state cap; it provides no comparison
against a streaming traversal, a larger cap or alternative algorithms. Those
variants were not run and must not be described as successful solutions.

Search took0.081seconds for the hidden arm and0.293seconds with the map known;
including compilation, phases took about1.50 and1.54seconds respectively. The
state limit, rather than the600second wall-clock limit, stopped the hidden arm.
No GPU, Azure resource or long unattended job was needed.

## Scientific verification and preservation

All25 fixtures pass, including exhaustive tiny injective maps/direct word-rule
products, partial-map consistency, repeated symbols, zero emissions, word reuse,
key versus derivation counts, and honest state/edge/time/compiler censors.

The independent audit imports no producer compiler, matcher, unifier or search.
It rebuilds51902 source-derived emission records, checks all10017 retained states
and10239 edges across both arms, and verifies parents, ranks, partial injections,
complete-node successors, saved frontier and the precise state-cap decision.
It uses repeat-distance patterns rather than the producer's first-occurrence
signature. Independent backward counting on the reference plaintext yields1,
matching E734 and the known-map arm. Complete-key witnesses and retained-DAG
replayed. No count of unsearched solutions is inferred.

Receipts: [evaluation](../results/E735/v1/evaluation.json),
[independent audit](../results/E735/v1/independent_audit.json),
[protocol](../experiments/E735_UNKNOWN_VISIBLE_KEY_PROTOCOL.md).
Storage guards finished cleanly. Native/protected corpora, source versions,
tokenization and earlier failed results remain unchanged. This one case is
closed: no new case, cap, traversal, prior or dictionary rescue follows it.
