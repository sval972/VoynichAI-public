# E086 — Source-traceable control-text extraction, v1

Frozen2026-09-27 before full extraction. Uses only E085 byte-pinned ready sources: PlinyPerseusLatin, CulpeperGutenbergEnglish and44-paragraph SefariaHebrewintroduction. Arabic remains deferred. This is text/source preparation, not normalization, vocabulary analysis or decoding. No Voynich text access or holdout evaluation.

## Latin contract

Parse the original UTF8TEI offline with no external entities, DTD or schema resolution. Retain all sourcebytes and SHA256. Record every body book/chapter division, paragraph, note, add, foreign, head, pagebreak and milestone, with deterministic structural path and exact rawbyte span/hash. No editorial correction. Source XML character references and XML line-ending handling are parsing, not orthographic normalization; preserve both original span and parsed characters.

For each body paragraph, expose a named MAIN_WITH_ADDITIONS reading: concatenate parsed character content in document order while excluding note subtrees and retaining their following tails. Keep every note separately, including nested inline markup and provenance. Include add/foreign text in this reading but retain all their spans/attributes and flag the paragraph. Preserve original whitespace and newline content after XML parsing; never insert spaces merely at inline-tag boundaries or silently join line-broken words. Book1/preface/contents, all heads, notes, page/section numbers remain identifiable records, not invisible deletions. A later protocol chooses eligibility and views; no word tokenization now.

Use original book/chapter labels; repeated or missing labels remain flagged, not repaired. Keep source page/milestone records with offsets rather than inventing physical manuscripts or asserting scan equivalence. Preserve text outside paragraphs through a separate body-text event coverage ledger or equivalent complete segment accounting; paragraph records alone must not silently lose verse/heading/other content.

## English contract

Parse original UTF8HTML with exact byte spans. Keep the complete heading hierarchy and paragraph/block records, plus page labels, footnote markers, image-reference metadata and explicit editorial/frontmatter/index/licence sections. No image resources are fetched. Preserve named/coded entities as original bytes and decoded text; keep spelling, punctuation, ligatures, Latin quotations and line-end hyphens unchanged. A break element can be represented as an explicitly sourced newline; distinguish that rendering decision from original literal whitespace.

The MAIN_DISPLAY reading may suppress page-number navigation spans while retaining them in an exclusion ledger. It must not remove plant names, foreign words, superscripts, additions or unusual typography because they look inconvenient. Original frontmatter, indexes, transcriber notes andGutenberg licence remain separate role labels/records. Identify roles by documented section structure/explicit source classes and exact frozen boundaries before feature analysis, not by desirable decoder content.

Use a source-position-preserving standardHTML parser for production and an independently implemented HTML5 parser for verification. If malformed nesting prevents trustworthy exact alignment, preserve the failure and narrow no scientific claim without a documented repair. Any added dependencies, wheels, caches and installtarget stay withinVoynichAI; pin package versions and preserve hashes. No downloaded site scripts execute.

## Hebrew contract

Preserve original JSON and each of44 text strings at exact JSON array index with value hash and complete edition metadata. Source Unicode and markup remain unchanged. Mark biblical citation/pointing handling as future view policy; do not normalize here. The introduction is not duplicated or merged with other edition labels to satisfy a later token budget.

## Verification and outputs

Before production, scientific fixtures cover nestednotes and retained tails; inlineadd/foreign splits; entities/numericreferences; CRLF/Unicode rawbyte offsets; self-closingtags; malformed/forbiddenXML; HTML voidtags/nesting/entities; page-label suppression without word-boundary invention; explicit break rendering; headings/roles; JSON-index value fidelity. Rawspan hashes must roundtrip exactly. Independently parse every extracted paragraph/note/structural label and compare readings/coverage; use a different parser implementation forXML andHTML. Any mismatch stops interpretation and preserves partialresults. Original sources, prior seals, parser code and provenance all hash-pinned at execution.

Save per-source checkpoints and test/verification records. Structural inventory only: sections, nodes, spans, annotations and coverage. No corpus word counts, language scores, dictionary coverage, final-form rates or new normalized view. Prior documentary sample exposure remains logged. Before any later feature design/model run, freeze source groups and fit/estimation/evaluation usage; untouched native holdouts remain closed.

## Resources and stopping

CPUtarget under5minutes per source/verification and150MB new artifacts excluding preserved dependencycache; no GPU/Azure. Hardwall10minutes per source or verification process; checkpoint/stop and preserve failure if exceeded. All outputs versioned insideVoynichAI; never overwrite sealed versions. Plain-language report, exact parser limitations and nextview/split decision required. Currentallowance85%remaining; continue toward requested50%remaining at a verified milestone.
