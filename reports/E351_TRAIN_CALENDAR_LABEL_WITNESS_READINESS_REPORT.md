_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E351: strict annotation-free label readiness fails

The frozen annotation-free single-token criterion gives **0/194** jointly clear labels and **0/194** clear literal-equal labels. G1/G2 PASS; G3/G4 FAIL. This does **not** mean all labels are illegible, all witnesses disagree, or the calendar lacks names. The criterion explicitly vetoes inline annotations, including position comments that need not express reading uncertainty.

## What was checked

Only the eight original TRAIN page labels on f71/f72 were selected at raw page headers before parsing. The preserved ZL3b/Eva- and IT2a/EvaT witnesses yielded 438 selected records, exactly two witnesses for the 219 metadata-shared loci. All 194 shared Lz records were paired; 25 Cc loci per witness were retained unscored for provenance. Original physical lines, source positions, raw strings, comments, boundaries, flags and both alphabets remain separate.

The old P0/P1 minimum-three-token line criterion was deliberately not reused. The new criterion instead requires a valid, nonlinked Lz locus with no parser flags, no inline annotations, one strict token and no boundary. Thresholds were at least 90% jointly clear and 80% jointly clear/literal-equal, each over the full original194. These are operational readiness gates, not semantic probabilities or significance tests.

| Page | Shared label loci | Jointly clear | Clear and literal-equal |
|---|---:|---:|---:|
| f71r | 15 | 0 | 0 |
| f71v | 15 | 0 | 0 |
| f72r1 | 15 | 0 | 0 |
| f72r2 | 29 | 0 | 0 |
| f72r3 | 30 | 0 | 0 |
| f72v1 | 30 | 0 | 0 |
| f72v2 | 30 | 0 | 0 |
| f72v3 | 30 | 0 | 0 |

Eight page labels are only two physical groups, and both are already documentary-exposed. E329 eligibility and all corpus/split versions stay unchanged. Labels are operational Lz annotations, not certified one-word names or individually mapped objects.

## Diagnostic limitation and next decision

After the frozen result, a single retained example was inspected to understand rejection: ZL f71r.2 records the position comment `<!10:00>` before two certain-boundary segments. It has no parser uncertainty flag, but the frozen criterion rejects its inline comment and multiple tokens. This is an illustrative record, not a new whole-corpus position-note frequency estimate. No comment was removed, no token joined, and no gate was rescored.

The next experiment should separately distinguish narrowly defined position-only comments from reading uncertainty. It must retain the exact source and all multiple-token cases, account for linked fragments, and register before revised counts. Such a correction is informed by this result and cannot be called fresh confirmation. Source position comments may eventually assist physical alignment, but they are not independent image verification or meanings. A one-token assumption also needs to remain a testable restriction rather than a definition of a label.

## Correctness and limits


Independent code verification certifies arithmetic and provenance, not independent handwritten readings. Literal equality across the preserved alphabets would not automatically certify physical sign identity. No source-language fitting, lexical name, phonetics, image alignment, validation/test content, new image or translation was used.

## Plain-language explanation

**Question.** Are the calendar labels reliably represented as single words in both saved transcriptions?

**Approach.** We kept every label and checked a strict rule requiring one token and no annotation or uncertain reading. We preserved both transcriptions rather than choosing the cleaner one.

**Findings.** No label passes the rule in both witnesses. But the rule treats a position note as disqualifying even when the text itself has no uncertainty flag. Some labels also contain more than one token.

**Limitations.** This failure describes our restrictive readiness rule, not proof that the manuscript cannot be read. A typed label may contain several words, and position metadata must be distinguished from uncertain handwriting.

**Next step.** Register a separate, narrowly specified check of position comments and multiple-token labels, preserving this first result and every original string. Physical matching to a picture and assigning meaning still require additional evidence.

Protocol and complete ledgers are under experiments/E351_TRAIN_calendar_label_witness_protocol.md and results/E351/v1; all scientific code and source bindings were frozen before extraction.
