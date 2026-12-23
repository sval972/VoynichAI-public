# E086 — Verified source-traceable extraction

Completed 2026-09-27 (America/Chicago); UTC execution crossed into September 28. This is corpus preparation, not a decoding result.

## Plain-language explanation

We need to know whether our decoding tools work outside the biblical texts used so far. Before testing that, we must turn the new books into usable data without accidentally mixing an author's text with editors' notes or losing parts of sentences.

We extracted the pinned Latin natural-history text, English herbal, and short Hebrew introduction. Every passage can be traced back to its original file. Separate parsing methods checked the results. The Latin source contains many critical notes; these remain available separately, while the main paragraph reading excludes their text. English page-number links are likewise preserved but excluded from its reading text.

This does not tell us the Voynich language or translate anything. It gives us better-controlled material for finding out when a decoding method succeeds or invents plausible-looking answers. The next step is to freeze text-selection and spelling rules before measuring vocabulary or running models.

## Contract and results

The [registered protocol](../experiments/E086_extraction_protocol_v1.md) fixes parsing and provenance policies. Raw E085 source versions are unchanged. No word normalization, vocabulary counts, language ranking, decoding, or native holdout access occurred.

| Source | Extracted structural records | Text-event records | Scope |
|---|---:|---:|---|
| Hebrew | 44 paragraph strings | JSON values retained exactly | Exact-version introduction only |
| Latin | 97,276 nodes, including 6,188 paragraphs | 622,777 | Complete TEI body character coverage |
| English | 16,461 elements, including 4,574 paragraphs | 25,732 | Explicit HTML body, including separate documentary roles |

Latin includes 69,141 notes, 5,790 additions, 575 foreign elements and 2,525 page breaks. A total of 4,612 paragraph records have descendant annotations. Counts refer to electronic markup, not independent manuscript observations. MAIN_WITH_ADDITIONS excludes note subtrees while preserving their tails; it includes additions and foreign text, retains source whitespace and makes no line-break word repairs. Text outside paragraphs is retained in the event ledger.

English retains 428 page-navigation text events separately and renders 2,732 explicit break elements as sourced newlines. All 93 image references are metadata only; no images were downloaded. Frontmatter, herbal, annexes, indexes, transcriber notes and Gutenberg material have distinct roles. These roles are preparation labels, not permission to silently discard contents.

Arabic remains deferred at the E085 structural gate. No different version was substituted.

## Independent verification

[Verifier](../tools/verify_traceable_controls.py) uses ElementTree tree construction and raw-fragment reconstruction independently of the production Expat callback extractor. Every captured Latin fragment, paragraph/note reading, annotation list, context, raw hash and text event is checked, including direct-text coverage for each body element. The parsers share Python's underlying XML infrastructure, so this is independent extraction logic, not an independent XML engine.

English uses pinned html5lib 1.1, independently of production HTMLParser. Its full tree, element attributes, reading text, direct text and event coverage agree. HTML5 reports zero parse errors. The first verifier development run failed because HTML5 moves two newline sequences after the explicit closing body into the body. The final comparison accounts for precisely those source-derived outside-body bytes; it does not trim arbitrary whitespace or change production outputs. CRLF-to-LF conversion is used only when comparing parser semantics. This limitation and the failed comparison are preserved in development note.

All 44 Hebrew values and JSON pointers match an independent JSON read. Nineteen scientific fixtures pass. Pinned local dependency files and all 4,083 previously sealed unique hashes pass. [Validation](../results/E086/v1/validation.json) records details. Exact source bytes, parsed characters, and rendered line breaks remain distinguishable.

## Limitations and interpretation

Electronic editions contain editorial choices, historical spelling, foreign passages and line-break artifacts. Byte provenance does not establish paleographic fidelity or original authorial wording. The Hebrew introduction is too narrowly scoped to stand in for the whole work. These three texts are not matched independent language replicates. Documentary exposure of source samples is already logged in E085; they must not be called pristine blind tests.

## Next decision

Freeze source groups and explicit normalized views before vocabulary analysis. Keep all future query groups out of fitting and feature design. Start with known-key anagram recovery to isolate vocabulary/domain failures before spending computation on unknown-key search. Preserve the older biblical benchmark and all native splits.
