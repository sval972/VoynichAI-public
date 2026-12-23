_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E256 — Word-gap relaxation is an explicit table counterfactual

2026-10-04. All correctness checks pass; the joint pair of descriptive predictions is **PASS**. Under the exact fixed books, 760of4514line/book/view records become supported only after allowing components to span stored word gaps; 897remain unsupported even with that relaxation. These totals contain correlated witnesses and two nested books, not4514independent physical passages. Neither outcome is a decipherment or a corpus correction.

## Frozen question and unchanged references

Only the two existing strict TRAINwitness archives entered through the sealed E253whole-line locator inventory:682ZLlines/5682references and1575ITlines/14251references,2257view-line occurrences/19933original dictionaries. All retained tokens, literal codepoints, boundaries, witness/source versions, group/page/locus/fold/positions and raw source checksums remain unchanged. Different witness sequences are analyzed separately, without alignment or merging. Archive admission can omit physical-line content; these are complete retained lines, not certified complete physical lines.

Boundary-respecting parsing forbids any component edge from spanning a recorded word cut. Its exact labelled graph-path count equals the product of the original E251individual-word path counts. Gap-spanning parsing uses an explicitly derived concatenation of those same literal token strings and allows component edges to cross the recorded cuts. It includes every boundary-respecting path. No spelling normalization, absent-character replacement, added table entry, glyph regrouping, plaintext-key search or translation occurred.

## Complete line categories

| Witness | Book | Retained lines | Original boundaries supported | Supported only spanning gaps | Unsupported even spanning gaps | Outside-character lines | Groups with relaxed failures |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL_strict-v1 | v1 | 682 | 486 | 99 | 97 | 6 | 37 /47 |
| ZL_strict-v1 | v2 | 682 | 447 | 126 | 109 | 6 | 37 /47 |
| IT_strict-v1 | v1 | 1575 | 1013 | 230 | 332 | 1 | 43 /47 |
| IT_strict-v1 | v2 | 1575 | 911 | 305 | 359 | 1 | 43 /47 |

All47TRAINgroups, including zero-support denominators, are retained per view/book. Exact minimum-crossing histograms are in view_summary.json and group_summary.json. Original-word failure rates from E205/E251 cannot be compared directly with these line failure counts: the unit changed, and one failed token can fail its entire retained line. No significance test, independence assumption, whole-manuscript estimate or heldout prediction was registered.

Each supported line retains the minimum number of recorded cuts that any complete component partition must span and one lexicographically selected interval partition attaining that minimum. Every spanned cut is explicitly listed. This is a minimum count and one witness partition, not proof that its particular selected cuts are mandatory in all partitions. A follow-up should compute cut-specific necessity before using such locations for an image check. Path counts distinguish graph paths with labels; they are not counts of distinct whole readings, probabilities or semantic confidence.

## Independent correctness and provenance

All73overlapping fixtures pass:16boundary/inventory cases and57retained literal-diagnosis/graph/contract fixtures. Production forward bounded-substring arithmetic was independently checked with whole-codeword reverse recursion, rebuilding both books from E201source rows. All4514complete line/book records,4514individual-word products,4514repartition invariance checks, minimum counts and lexicographic interval certificates agree exactly. All19933original reference dictionaries/sourcehashes/split and foldroles, categories/group denominators/predictions/prior seals pass. Unknown-character positions remain saved.


## Interpretation and next discriminatory work

The measurement separates a word-barrier restriction from literal fixed-book syntax. A rescued line demonstrates that this restriction matters for that line in this model. A residual failure demonstrates that relaxing it is insufficient. Neither identifies the writer's actual components or tells us whether a visible gap marked a semantic word. The published artificial books were designed with manuscript properties, and unrestricted concatenation is more permissive than their actual deck process; high support is discovery resemblance rather than historical confirmation. E205's original strict family gates remain failed.

Preserve the complete inventory. Register cut-specific required/optional/impossible crossings on fixed cases, qualify the arithmetic with exhaustive small examples, and compare any model-required crossings against already exposed TRAINimages with uncertainty intact. Do not silently join the corpus, patch the books, rank languages or adopt the artificial plaintext labels. Continue the separately frozen E257search-basin diagnostic; synthetic recovery and native family support are different requirements.

## Plain-language explanation

**Question.** Do the fixed practice tables fail because we forbid a component from reaching across a space?

**Approach.** We kept every stored word unchanged and checked two rules: components must stay within words, or they may cross the recorded spaces. We independently checked every result.

**Findings.** With the stricter table, the new permission makes126of235failing ZLlines and305of664failing ITlines fit. Another109and359stillfail, respectively. The two transcriptions remain separate. The saved results also show the fewest spaces that a permitted partition must cross.

**Limitations.** Permission to cross a space is a mathematical assumption. It does not show that the writer did so, that the table is historically correct, or that we can read the line. A single selected partition cannot tell us which specific spaces every alternative must cross.

**Next step.** Determine which crossings are unavoidable and inspect those requirements against carefully located training images, preserving ambiguous cases.

[Protocol](../experiments/E256_TRAIN_word_gap_counterfactual_protocol_v1.md), view totals, all groups, [audit](../results/E256/v1/validation.json).
