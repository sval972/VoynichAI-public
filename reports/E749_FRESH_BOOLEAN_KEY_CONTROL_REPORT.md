_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E749 — A full compatible key found, but it is not the source key

16 October 2026. Complete; P0/P1 PASS, P2 FAIL.
**Two distinct keys certified relative to the supplied finite model.**
No native Voynich key, language, sound or meaning identified.

## Plain-language explanation

**Question.** Can the global Boolean approach find a full key for a constructed
cipher, and will the first valid key be the intended one?

**Approach.** We selected a new 41-unit passage with 17 different symbols from
a third source group, excluding both earlier controls' groups. We hid its key
and supplied the correct alphabet, an unordered inventory of training words and
explicit sound-change rules. A single bounded solver call searched for any
complete key and sequence of words satisfying all those requirements together.

**Finding.** It found a complete key, and an independent checker verified the
whole decoded stream and every word/rule step. However, that key differs from
the source key. The original key also has a verified complete derivation. Thus
at least two different keys fit this passage under the supplied model.

**Why this matters.** The tool can now find and verify a complete key in this
kind of control; earlier partial-key searches ran out of space. More significantly,
we have a concrete demonstration that finding a compatible decoding is not
enough to identify the intended text, even after supplying substantial language
information. Additional independent evidence must distinguish readings.

**Limitations.** This is one constructed, already exposed training passage with
uncertain source annotations and strong oracles. It does not show that the
Voynich manuscript uses this language or mechanism. The earlier controls used
different passages: no fair speed comparison or general improvement rate is
claimed. We found one solver candidate, not all keys, and did not rank it as
plausible or meaningful.

**Next step.** Consolidate the checked result and sharpen the requirement for
independent constraints on any proposed reading. A future test should measure
prediction on independently reserved material under one unchanged key/mechanism,
or use a separately established physical/semantic anchor. Do not tune a score,
choose another model or add hand-picked words to rescue this passage.

## Registered case and oracle boundaries

[Protocol](../experiments/E749_FRESH_BOOLEAN_KEY_CONTROL_PROTOCOL.md) registered
first eligible passage was case 3/block 0; cases 0/2 and all their source groups
were excluded. Length 41 units, 17 anonymous labels, first-occurrence renaming.
No alternate window or fallback. The selected source includes annotation
uncertainty; known literal construction is not historical annotation accuracy.

Model inputs: 52 literal units, 2,257 unordered word types from already exposed
training data, 1,468 identified rules. These are language/alphabet/vocabulary/rule
read only the minimal anonymous input and pinned software/hash manifests. Its
code/data flow was reviewed independently; no operating-system isolation claim.

The supplied-reference-map control used the unchanged original solver and gave
one visible map with **24 labelled analyses**, exactly matching E734. This
counts grammatical derivations of the same stream, not 24 different keys. Its
successful process exit were frozen before comparison with the reference.

## Global constraint search and certificates

The first complete local relaxation graph was built with uniform initial letter
domains: 1,470 backward cells, 1,281 reachable nodes and 348,543 labelled edges.
Only that complete graph entered encoding. The registered one-pass propagation
reported PASS_CAP for further propagation; this did not censor the saved graph
and no subsequent domain narrowing or second pass was used by the encoder.

The E746 encoding produced **350,708 Boolean variables and 2,216,011 clauses**.
Exactly one value per label, injectivity, root activity, edge/continuation and
literal assignment constraints enforce a single common key and a full path.
The E748-qualified no-proof g4 adapter made one call, with fixed defaults,
120 seconds/one million conflicts, no scoring, phase tuning or second candidate.

Preparation/encoding took 26.98 s;
the adapter phase took 39.48 s, including its solver setup;
times, not a matched benchmark against earlier different cases.

The returned key has a checked 23-edge original word/rule witness. The distinct
reference key has a checked seven-edge witness and 24 labelled analyses. The
auditor constructed a complete satisfying Boolean extension of the reference
path as well. Therefore the lower bound on distinct valid keys is **two**.
Exact total key count remains null; uniqueness is disproved for this passage
and supplied finite model, not for a language, script or the manuscript.

P0 selection/data-flow/known control/graph/CNF/model/witness audit PASS.
P1 at least one valid hidden-key candidate PASS. P2 first candidate equals
reference FAIL. The solver found compatibility, not the intended reading.
No unchecked UNSAT result, preferred candidate, semantic translation or
deciphered-percentage claim was accepted.

## Independent verification and preservation

The auditor imported no producer compiler, matcher, pruner, encoder or backend
helper. It independently reconstructed all 51,902 transition records/digest,
every backward cell and complete local edge; re-derived every CNF variable and
clause; checked the candidate model against all clauses; and verified the key
and original word/rule equations, emissions, spans and complete output. It also
checked all 29 states/42 edges of the known-map graph and independently counted
24 reference-stream analyses. Complete source-key and candidate certificates
establish the finite nonuniqueness result constructively.

The audit took 19.40 s with graph/CNF checkpoints. This is a second
candidate's wrongness is retained; no extra candidate, score, vocabulary, rule,
window, cap or traversal rescue was attempted. Scope is closed.

full model/ledger/CNF, graphs and both certificates are preserved. No new corpus,
native or protected text, network request, install, GPU, Azure or reset was used.

[Independent audit](../results/E749/v1/independent_audit.json) ·
[Frozen-output evaluation](../results/E749/v1/evaluation.json)
