# E673: authentic source format is traceable; page grammar needs a disclosed extension

## Plain-language explanation

**Question.** Do the downloaded cipher transcription and German answer have
enough consistent structure to investigate their correspondence safely?

**Approach.** Index every byte, physical line, format event and literal field.
Keep indentation, comments, uncertainty, catchwords and answer notation. Do not
turn a field into a manuscript glyph or a German word by assumption.

**Findings.** All332240bytes of both sources replay exactly. Each file has1769
body lines and50catchword lines, despite very different blank-line formatting.
The strict grammar recognizes103page headers in both, with no duplicates or
body before a header. It also flags two unparsed page-like comments per file:
they omit the space between ##andPAGE, for labels33and100.

**Significance.** Matching body/event counts provide a useful correspondence
lead, but not proof of aligned translations. We also know exactly why the
current page grammar is incomplete. An explicit generic header extension can
be tested next without repairing either original file or guessing word breaks.

**Limitations.** The current parser associates text after the two unparsed
events with the preceding recognized header; those associations are conditional
on its strict grammar and must not be treated as complete physical-page truth.
Answer capitals, logograms and uncertain marks remain unresolved. Exact
decoder scoring and source-language inference are still not ready.

**Next step.** Separately register the generic optional-space header rule and
test whether the entire ordered sequence of nonblank format events agrees.
Only if it does, retain prospective body-line correspondence candidates with
raw references. No fuzzy resynchronization or plaintext-word joining.

## Complete fixed-format inventory

|Source|Physical lines|Blank lines|Body lines|Catchword lines|Parsed page headers|Blank-delimited body runs|
|---|---:|---:|---:|---:|---:|---:|
|cipher_transcription|3858|1924|1769|50|103|1768|
|german_deciphered|1934|0|1769|50|103|105|

Both files have12comment lines under the strict rule, including the two flagged
page-like events. Raw source events remain unchanged. There are74992cipher
candidate fields and13653answer candidate fields, including catchwords in their
separate role. These are code/text fields, not matched units or decoded words.
The very different run counts show why blank-delimited groups cannot simply
be assumed to be aligned units across the sources.

The cipher flags261fields with ASCIIcapitals,2with question marks,4with braces,
and1with an asterisk. The answer has2415capital-containing fields,2question,
4brace and452asterisk fields. Marker presence is literal descriptive evidence,
not a resolved expansion or a reason to strip an inconvenient token.

All103recognized page IDs have unique counterparts. The registered minimal
page-counterpart gate passes for those recognized IDs. The separate unparsed
event warnings remain, so this is not a complete page mapping, full-key
readiness or a translation-pair certificate. No source/view is silently replaced.

## Qualification and verification

Sixteen scientific fixtures and4096seed673generated UTF8documents pass. They
cover byte/codepoint offsets, CRLF/unfinished records, indented/duplicate/
unparsed headers, preheader body, catchword attachment, wrapped runs, answer
marks, empty pairing and protected-role rejection. Every case agrees with
independent manual scanners; run membership is reconstructed after line scanning.

Source output freezes precede independent replay. All bytes, raw pieces,
field offsets/roles/flags, original line kinds, page ownership, body runs and
paired-page denominators audit. No format or pairing producer is imported by
the checker. P1/P2/P3pass. Four monitored CPU stages finish in seconds, without
physical disk events or logical repair. The LR080raw-source retention addendum
is included; its original seal remains unchanged.

Whole authentic work stays exposed DEVELOPMENT. No new source/image, native/
protected text feature, decoder/LM training, GPU/Azure, publication/contact or
reset. Unequal physical-line counts are retained rather than normalized away.

[Protocol](../experiments/E673_AUTHENTIC_CIPHER_FORMAT_INDEX_PROTOCOL.md),
inventory,
page counterparts,
independent audit.
