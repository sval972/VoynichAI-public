_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E175: Fixed natural-page corners with provisional labels

## Question, frozen scope and chronology

Can a fixed reader produce text on naturally occurring page regions when synthetic white controls remain empty? We retained all four exact 192-by-192 corners of each of the four existing FIT JPEGs. All 16 crops were chosen geometrically before reader outputs; none was moved, replaced or discarded. We also replayed the first eligible E172 line from each source, preserving its box, mask and reference. [Protocol](../experiments/E175_natural_corner_protocol_v1.md), [registration](../data/metadata/E175_preregistration.json), exposure.

A single assistant reviewed the complete crop packet before any candidate features, logits or answers. The review was blind to these candidate outputs but knew the source and project context. Its complete ledger and hashes were committed before inference. Annotations, freeze, local chronology. This is provisional visual evidence, not independent adjudication or gold truth. Uncertain and visibly marked corners remain in every result.


## Observed annotations and answers

Overlapping annotation flags: visible writing/marks 2; edge, binding or outside paper 16; faint/undecidable 16; apparently writing-free paper 0. These are descriptive counts of this exact reused packet, not population estimates.

| Arm | Decoder | Nonempty among all 16 | Provisionally writing-free cases | Nonempty within that subset | Subset status |
|---|---|---|---|---|---|
| paired_coarse | greedy | 1 | 0 | 0 | unassessable |
| paired_coarse | beam32 | 1 | 0 | 0 | unassessable |
| mispaired_coarse | greedy | 0 | 0 | 0 | unassessable |
| mispaired_coarse | beam32 | 0 | 0 | 0 | unassessable |
| paired_fine | greedy | 1 | 0 | 0 | unassessable |
| paired_fine | beam32 | 1 | 0 | 0 | unassessable |
| mispaired_fine | greedy | 2 | 0 | 0 | unassessable |
| mispaired_fine | beam32 | 2 | 0 | 0 | unassessable |

Answers on visible or uncertain marks are not called false text. Even a nonempty answer on provisionally writing-free paper remains a qualified observation because one reviewer can miss faint ink. Empty is an explicitly recorded hypothesis for every candidate, not an asserted correct label for every region. No true false-text rate or calibrated threshold is estimated. All output probabilities and beam bounds, [metrics](../results/E175/v1/metrics.json).

## Complete case matrix

Column order retains coarse paired, coarse mismatched, fine paired and fine mismatched, with greedy then beam32 for each. Unicode codepoints are displayed to avoid implying phonetic readings. Empty denotes the selected zero-character transcript, not certified blank pixels.

| Case | Frozen flags | paired_coarse greedy | paired_coarse beam32 | mispaired_coarse greedy | mispaired_coarse beam32 | paired_fine greedy | paired_fine beam32 | mispaired_fine greedy | mispaired_fine beam32 |
|---|---|---|---|---|---|---|---|---|---|
| corner:fit01:top_left | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |
| corner:fit01:top_right | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |
| corner:fit01:bottom_left | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |
| corner:fit01:bottom_right | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |
| corner:fit02:top_left | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |
| corner:fit02:top_right | edge_binding_or_outside_paper, faint_or_undecidable | U+05DC | U+05DC | empty | empty | empty | empty | empty | empty |
| corner:fit02:bottom_left | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |
| corner:fit02:bottom_right | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |
| corner:fit03:top_left | visible_writing_or_marks, edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | U+05DD | U+05DD | U+05D7 U+05E4 | U+05D7 U+05E4 |
| corner:fit03:top_right | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |
| corner:fit03:bottom_left | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |
| corner:fit03:bottom_right | visible_writing_or_marks, edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |
| corner:fit04:top_left | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | U+05D7 | U+05D7 |
| corner:fit04:top_right | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |
| corner:fit04:bottom_left | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |
| corner:fit04:bottom_right | edge_binding_or_outside_paper, faint_or_undecidable | empty | empty | empty | empty | empty | empty | empty | empty |

## Correctness checks and limitations

The primary completeness/replay prediction is **PASS**: all 160 outputs and all 32 positive-control replays match the frozen computation. 141 fixtures pass; all 20 exact source crops, 16 ledger records and 40 scalar feature reconstructions are checked. 480 independent CTC graph probabilities and 2560 pruned beam bounds agree; 11912 sealed earlier paths retain their hashes. [Validation](../results/E175/v1/validation.json), [summary](../results/E175/v1/summary.json).

Squares have only 16 feature steps, substantially shorter than many training lines; this challenge cannot establish refusal on long natural-paper regions. Corners often include edges, marks or dark scanning areas, and they do not represent a random background population. Source identity, rights and glyph truth remain unresolved. The original strict floating-point verifier failed after independent feature recomputation introduced tiny rounding differences. Its original code, registration and failed log remain preserved. Versioned verification amendment permits1e-8 absolute score rounding while preserving exact transcript labels, beam order, counts, features and all original positive replays. The corrected verifier passes without any inference rerun. No storage event occurred.

No weights, frontend, normalization, threshold, selected model or source labels changed. No CAL, native, FINAL, unselected or author-test material entered this diagnostic. No GPU, Azure, publication or researcher contact.

## Next step

Numerically qualify the already documented [recurrent architecture](../experiments/E176_recurrent_design_brief_v2.md) without manuscript data before a separate FIT-only training experiment. Natural-paper refusal will still require independently adjudicated, prospectively fixed regions spanning relevant lengths. This packet cannot supply that certification.

## Plain-language explanation

We wanted to check whether real page texture could make the reader invent text. We took the same four corners from each practice page and described what was visible before asking the models for answers. Some corners contain marks or page edges, so they cannot honestly be treated as clean blank paper.

The table shows every answer, including uncertain cases. Each correctly paired reader returned a nonempty answer on 1 (coarse) and 1 (fine) of the 16 boundary crops. Because these regions include edges or unresolved marks, this does not establish that either answer is invented text. The apparently writing-free subset contains 0 corners; its results describe only this small, provisionally reviewed set. Reading nothing on a crop would not prove that the reader always refuses blank pages, and reading something on a marked crop would not automatically be a false answer.

The calculation checks passed, and replaying old practice lines gave exactly the old answers. No new training occurred. Next we will check a model that can use context across an entire line, while keeping image accuracy and invented-text controls separate. No Voynich text has been translated.
