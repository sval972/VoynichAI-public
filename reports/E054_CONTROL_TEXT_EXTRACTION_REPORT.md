# E054 - Source-preserving control-text extraction

## Plain-language explanation

We now have a checked text layer for all twenty control books. The original files remain untouched. The parser separates the main verses from footnotes, editorial notes, section labels and machine annotations, while keeping every removed item available for inspection.

This matters for the Hebrew clue: leaving Hebrew glosses inside the English sample, or English editorial notes inside the Hebrew sample, could produce misleading comparisons. The tests specifically catch those cases. They also preserve punctuation across markup boundaries, alternative Hebrew readings, and the two words marked as Aramaic rather than silently treating them as Hebrew.

The result is reliable preparation, not a language identification. We have not yet decided how to treat final-letter variants, vowel marks, ligatures or word boundaries for statistical comparison. Those choices will be named and frozen next. No language scores or new Voynich experiments were run during extraction.

## Scope and preserved layers

[Protocol](../experiments/E054_control_extraction_protocol_v1.md), [registration](../data/metadata/E054_preregistration.json). Exactly the twenty E053 scoped sources; no download or source substitution. Each verse retains its source file/hash/encoding, original identifier, decoded-source offsets and full raw block. Outside-verse spans remain in separate records, so the entire decoded source is accounted for.

Hebrew direct OSIS word elements are the base layer. Their attributes, pointing, slashes, word IDs, ketiv flags and language flags remain intact. Direct punctuation/layout segments and all editorial notes/readings remain separate. A named display layer joins base words with one space; it is not yet a final tokenization policy. No qere was silently substituted for a ketiv.

USFM literal word surfaces remain in order, with footnotes, word attributes, section headings and wrappers separated into source-span records. Apostrophes outside word wrappers remain attached as written. Paragraph markers become explicit separator events. Latin verse bodies use their declared Windows-1252 decoding and HTML character-reference semantics, while preserving original markup, ligatures and case.

## Coverage and annotation findings

| Source | Verse records | Preserved annotation details |
|---|---:|---|
| Hebrew | 5,853 | 79,982 direct base-word records;694 editorial notes;18,380 boundary/layout segments;67 ketiv flags;2 A-language word flags |
| Arabic | 5,852 | 182 section-heading exclusions and821 paragraph events |
| English | 5,852 | 208 footnotes;135,597 annotated word-wrapper surfaces/attribute records;2,195 paragraph events |
| Latin | 5,846 | Every explicit verse body, brace label and BR boundary retained |

The two A-language IDs remain01uf2 and01LA6 in Genesis31:47. They were not deleted. These are source annotation counts, not newly computed language-feature statistics. Wrapper counts are not English word counts: unwrapped text also exists. Note counts are not a measure of editorial reliability.

No Hebrew/Arabic-script alert remains in the English main layer, and no ASCII-letter alert remains in the Hebrew main layer. That is a useful diagnostic, not proof of monolingual meaning. Complete source reconstruction and annotation checks provide the stronger parser evidence. All original foreign-script notes remain in their ledgers.

## Verification

Fifteen tests cover all40 fixed samples and adversarial cases: foreign-language footnotes, alternate readings, nested note metadata, apostrophes, adjacent wrappers, slashes, large-letter segments, maqaf/paragraph markers, mixed-language flags, entities, duplicate verses and malformed/unknown markup.

The independent verifier checks23,403 verse records,79,982 base-word records,739,318 events/segments and complete coverage of11,878,074 decoded source characters. It reconstructs Hebrew base membership directly from whole-file XML, USFM text with separate block-based logic, and Latin entity-decoded bodies independently. Every saved raw slice and exclusion span agrees with the source. All1,720 prior hashes remain intact. [Validation](../results/E054/v1/validation.json); [extraction results](../results/E054/v1/results.json).

Extraction took24.15seconds and saved about12.81MB before final sealing, with every book checkpointed. The run's pending-verification label is superseded by the separate passing validation record. No source grammar failure or dropped verse occurred. No GPU/Azure or active job; no native text or language distance was accessed.

## Limits and next step

This scoped parser is validated for these pinned source files, not all OSIS/USFM/HTML. Source editions and their editorial choices remain fallible. Main-text extraction does not define a phonetic alphabet or prove correspondence with Voynich. E038 historical handwriting controls remain a separate unresolved requirement.

[E055 design](../experiments/E055_design_brief.md) freezes transparent orthographic/token views and book-level calibration splits. Hebrew final forms must have explicit preserved/folded alternatives; Latin ligatures and vowel-deleted comparators must be declared; Arabic diacritic handling must not silently merge letters. Known-language evaluation and absent-language controls must precede any native language ranking.
