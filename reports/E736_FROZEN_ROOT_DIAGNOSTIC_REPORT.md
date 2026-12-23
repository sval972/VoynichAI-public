# E736 — What filled the hidden-key search frontier?

16 October2026. Completed fixed-output diagnostic, no new key search. E735's
SEARCH_INSUFFICIENT result remains unchanged. Scope now closed.

## Plain-language explanation

**Question.** Did the hidden-key test fail because the correct starting point was
missing, or because the program stopped before following any starting point?

**Approach.** We listed every first step permitted by the frozen vocabulary,
joining rules and anonymous letter pattern. We compared that list with the saved
search frontier and, afterwards, with the known answer. We did not follow any
of the possibilities further or rerun the search.

**Finding.** There are10778 distinct possible next states. The program retained
9999 of them, including the one consistent with the actual mapping, but stopped
before visiting any. The correct first step was therefore available. The
particular implementation filled its state budget while batching alternatives.

**Significance.** This identifies a concrete engineering limit. It does not
establish that later search would be easy, that the true key would be unique, or
that the same model suits Voynich. Looking at the answer afterwards helps explain
a failure; it is not a legitimate way to choose a key for an unread manuscript.

**Next step.** Preserve this failed control and its diagnostic. Future solver
designs should account explicitly for frontier memory and incremental expansion,
but this closed case will not be retried. For the manuscript itself, independent
evidence about glyph units and reliable anchors remains more valuable than
generating more unconstrained candidate readings.

## Registered measurements

The E735 root has11045 matching labelled rule/word edges, representing10778
distinct child states and267 duplicate labelled edges. None is terminal. E735
retained10222 edges and9999 children;823 edges and779 distinct children were
omitted when its total state count reached10000 including the root.

Exactly one first edge agrees with every already assigned part of the reference
visible key. It is also the first edge of the known-map successful witness.
Its zero-based traversal ordinal is6014; it emits5 units and binds5 visible
labels. It was retained. Thus P1 (more children than available slots) and P2
(a reference-consistent edge retained) pass. **P3 (successful first edge omitted)
fails.** This negative prediction is preserved, rather than reframed as success.

| Emitted units | Root edges | Retained edges | Reference-consistent |
|---:|---:|---:|---:|
|12|2|2|0|
|11|38|38|0|
|10|162|162|0|
|9|324|324|0|
|8|817|817|0|
|7|2000|2000|0|
|6|2553|2553|0|
|5|2521|2521|1|
|4|2091|1805|0|
|3|355|0|0|
|2|169|0|0|
|1|13|0|0|

These are possibilities under a strong language/vocabulary/unit oracle. Partial
keys disagreeing with the reference are not decoded letters. Reference-compatible
does not imply that every continuation works, and lack of compatibility with
this particular reference does not prove a different key has no valid reading.
The recorded P(52-k,21-k) values count raw injective completions afterk bindings,
not grammar-feasible keys, calibrated probabilities or recovered true information.
No child was expanded in this diagnostic and no unsearched solution count exists.

## Qualification, correction and preservation

V1 passed its11 basic fixtures but emitted rows in compiler order rather than
the protocol's root traversal order. Code inspection caught the defect before
reading its summary or conducting the independent audit. V1 code, outputs and
failure notice remain intact. The additive v2 wrapper only sorts the same rows
by descending emitted length, word string and rule ID, then resets ordinals.
All nonordinal row fields are identical across versions. V2 passes12 fixtures,
including the new order regression. No source, cap or search policy changed.

The independent checker imports no producer functions. It rebuilds51902 compiler
records and verifies all11045 root rows via repeat-distance patterns, independently
reconstructs assignments, checks every raw-completion count using factorials,
and reproduces all histograms, retained states and known-edge attribution. Its
audit passes. Both producer guards and the audit guard finish without physical
storage errors. Local CPU only; no new corpus/protected exposure, GPU, cloud
resource, publication or reset redemption.

[Protocol](../experiments/E736_FROZEN_ROOT_DIAGNOSTIC_PROTOCOL.md) ·
[Frozen summary](../results/E736/v2/summary.json) ·
[Independent audit](../results/E736/v2/independent_audit.json) ·
Preserved v1 ordering failure.
