_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E012: a source-traceable historical comparator

Completed 2026-09-19. Canonical inventory: `results/E012/v2/`. E012 v1 is retained as a failed comment-inventory run, not the accepted result. [Frozen protocol](../experiments/E012_source_protocol_v1.md); readiness decisions; [independent verification](../results/E012/v2/validation.json).

## Plain-language explanation

We now have a historical manuscript transcription in which each word can be traced to its source location, with original-looking and expanded scholarly readings kept together. This is a better comparison resource than a flattened text file, because it preserves information about lines, pages and editorial changes.

The audit recovered **63,226 word records**. **59,547** have none of our conservative structural warning flags. That does not mean every reading is correct: it means those records avoid the particular ambiguities the audit checks. Some source word records represent individual characters, editorial alternatives or material divided by a line boundary, so this count is not the same as the catalogue's linguistic word count.

The key limitation is that the two readings differ in letter forms as well as abbreviations. Comparing them wholesale would mix several causes. Next we will isolate explicitly marked abbreviation changes with unchanged surrounding text, preserving genuine line boundaries and rejecting ambiguous cases.

An independent audit found that our first parser inventory mistakenly assigned comments from the character-definition file to the manuscript. We preserved that failed version, repaired the comment handling and verified that every word reading and layout marker stayed identical. The repaired inventory and all 97 scientific tests pass. This is progress toward a trustworthy historical control, not a decipherment result.

## Source and scope


The frozen bounded acquisition downloaded eight documentation/schema files and one corpus response, totaling 6,139,929 bytes. Exact JSON response and derived UTF-8 XML are preserved locally. No fallback source, archive crawl, statistical similarity selection, GPU or Azure was used.

The [editorial-level documentation](https://www.menota.org/HB2_ch3.xml) distinguishes facsimile and diplomatic textual representations. This source has explicit paired alternatives. Facsimile is not an image, and diplomatic differences do not isolate abbreviation alone. Source text is not lowercased, normalized or stripped of private-use characters. Named entities resolve only against the explicitly downloaded, hashed local file; its 2025-12-10 date postdates the 2016 edition, so the historical definition version remains uncertain.

## Verified inventory

| Item | Count |
|---|---:|
| All source word records retained | 63,226 |
| Exactly one facsimile and one diplomatic alternative | 62,583 |
| Records with no registered warning flag | 59,547 |
| Records with one or more flags | 3,679 |
| Distinct printed page labels with records | 123 |
| Original-layout page / line events | 171 / 3,948 |
| All physical and editorial layout events | 5,054 |
| Word records containing a layout marker | 935 |
| Named entity names referenced in word fragments | 68 |

Counts are inventory quantities, not independent statistical samples. Warning categories overlap. There are 355 records without a facsimile alternative, 296 without a diplomatic alternative, and one with two diplomatic alternatives. Unsupported descendant markup flags 1,601 records; whitespace occurs in 978 facsimile and 942 diplomatic alternatives. These records remain in the inventory. Additions, deletions, supplied/uncertain readings and other interventions are flagged separately.

The catalogue/header's 62,586-word extent differs from our 63,226 XML `w` elements and from 62,583 one-to-one pairs. Different definitions and character/alternative markup may contribute; the exact reconciliation is unresolved. We do not silently force the inventory to equal the catalogue count.

One printed page label repeats; 43 original-layout page/column/line label keys repeat. We retain unique source-event paths rather than merging equal labels. Pagination cannot be treated as independent physical folios without further evidence. Eight literal replacement characters are present in the XML: four in a comment, and four across the paired alternatives of one character record. They are preserved, not guessed. Combining and private-use codepoints are inventoried, not assumed to be single historical letters.

## Readiness decision

| Gate | Result | Practical meaning |
|---|---|---|
| R1 provenance/access | Pass | Identifiable scholarly edition and reproducible source chain |
| R2 representation | Pass | Editorial levels and unresolved signs remain explicit |
| R3 physical grouping | Partial | Real anchors exist; conservative contiguous runs still need construction |
| R4 abbreviation alignment | Partial | Editorial pairs exist; a wholesale abbreviation-only interpretation fails |
| R5 parse/integrity | Pass | Complete source-linked inventory independently reconstructs |

The source is ready for traceable token preparation. It is not yet ready for physical-line statistics or an abbreviation-only causal comparison. Its useful paired structure justifies continuing with Wormianus; the fallback is unnecessary. No entropy, cross-token association or Voynich-versus-historical comparison was computed in E012.

## Verification and preservation

The independent verifier uses separately expanded numeric entity references and ElementTree, then checks every word/alternative fragment, text, anchor, flag, redacted inventory and layout transition against the source. It reconstructs all aggregate categories, comments, duplicate labels and totals. All **63,226 records**, **5,054 milestones** and **97 tests** pass; prior frozen experiments and holdouts remain intact.

V1 failed because external-DTD comments inherited the manuscript comment callback. V2 suppresses that callback only for the external definitions and adds a regression test. The failed run, source-code snapshots and failure marker remain under `results/E012/`; v1 and v2 decompressed word/alternative/milestone payloads are byte-identical. The accepted run took 18.63 seconds. Independent verification does not prove the edition's readings against manuscript images or recover the 2016 entity-definition version.

## Next decision

Proceed to the [E013 design brief](../experiments/E013_design_brief.md): explicitly aligned abbreviation spans, unchanged surroundings and conservative physical runs. Keep EDGE_EVA/STA as structural baselines; no further context search. H003 remains a hypothesis. Independent image adjudication, generalizable historical controls, main-holdout confirmation and publication novelty remain unfinished.
