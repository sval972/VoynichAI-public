_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E751 — Where the two frozen compatible keys disagree

16 October 2026. Complete; P0/P1/P2 PASS. Frozen certificates only, no new search.

## Plain-language explanation

**Question.** How different is the solver's compatible answer from the source
answer, and is it just a harmless renaming that leaves the whole model unchanged?

**Approach.** We compared only the two already saved, verified keys and their
word/rule paths. We counted the symbol assignments and output positions where
they disagree, and checked their relation to the model's existing unit profiles.
No new key was searched for, no model was tuned, and no new text was examined.

**Finding.** The keys disagree on 15 of 17 symbol assignments and 33 of 41 output
positions. Their two paths organize the same anonymous cipher quite differently.
The alternative is not a renaming that preserves the complete supplied word/rule
presentation: every differing assignment violates a necessary profile invariant.
Nevertheless, both particular passage readings satisfy that model.

**Why this matters.** The ambiguity is substantial in this constructed example.
An internally consistent answer can be largely wrong about its intended text,
even when the whole language presentation has no nontrivial relabeling symmetry.
We need independent evidence to identify intended readings, not just a valid fit.

**Limitations.** This is one pair of keys and one saved derivation per key. Other
derivations and keys were not enumerated. The counts are not Voynich accuracy,
a general error rate, semantic evidence or an explanation of the solver's choice.
The source annotations and supplied vocabulary/rules retain their earlier limits.

**Next step.** The next research design should specify an independent predictive
or physical constraint and its evidence requirements before another interpretation
test. Do not change this case's score, rules, dictionary or word boundaries to
rescue the nonreference key. At this milestone the human allowance stop is reached.

## Registered diagnostics

The [protocol](../experiments/E751_FROZEN_KEY_PAIR_PROTOCOL.md) preceded these new
diagnostic counts. Its majority-disagreement prediction passes for both labels
and positions. The invariant-conflict prediction also passes: all 15 differing
unit images have different profiles, independently rebuilt from the unchanged
minimal finite word/rule input. Thus the partial relabeling between these maps
cannot extend to an automorphism preserving that whole presentation. This is
not a claim about every accepted-language automorphism or historical sound value.
The original E743 unused-container read qualification remains preserved.

The keys agree on two labels and eight positions, forming seven maximal agreement
runs. Every per-label occurrence coordinate, per-position step/offset and maximal
run is retained. No native glyph correspondence is proposed.

| Saved witness descriptor | Reference key | Nonreference candidate |
|---|---:|---:|
| Word/rule steps | 7 | 23 |
| Identity-rule steps | 3 | 15 |
| Nonidentity-rule steps | 4 | 8 |
| Zero-emission steps | 0 | 7 |
| Positive-emission steps | 7 | 16 |
| Sum of source word units | 42 | 48 |
| Total emitted units | 41 | 41 |
| Unique internal positive-emission ends | 6 | 15 |

The two internal-end sets share one coordinate; their union has 20 coordinates.
These are positions in constructed word/rule derivations, not observed physical
word spaces or native semantic boundaries. All raw repeated/zero-width spans
are retained; deduplication is used only for the explicitly labelled end sets.

A zero-emission identity step is allowed when a preceding joining rule already
consumed the complete next word as its pending prefix. Clearing that nonempty
prefix advances the qualified graph rank despite adding no further output.
It is not an arbitrary deletion rule or evidence of nulls in the manuscript.
The observed difference between these two witnesses does not show that all paths
for either key have these lengths, or that zero emissions caused the wrong key.
No new search or rule-disabling counterfactual was run.

## Independent verification and preservation

Ten descriptive fixtures and three independent literal certificate fixtures
passed, including a valid zero-output identity step, repeated-label coverage
and refusal of an invalid overlapping/nonemitting nonidentity step. The auditor
imported no producer diagnostic helper. It checked every original word/rule
equation and rank, all 17 label rows/41 position rows, both paths' step and span
counts, every emitted end and agreement run, and independently rebuilt all
52 global unit profiles. Predictions were recomputed directly.

The original keys, model, E749 outcomes and v0.16 paper remain unchanged. No
solver, candidate selection, plaintext source, provider container, new corpus,
protected/native text, network, image, GPU, Azure or reset was used. Both guards
implementation, not external review. Scope closed; all artifacts saved locally.

[Summary](../results/E751/v1/summary.json) ·
[Independent audit](../results/E751/v1/independent_audit.json) ·
[Current internal paper](../papers/component_cipher_controls/v0.16/manuscript.md)
