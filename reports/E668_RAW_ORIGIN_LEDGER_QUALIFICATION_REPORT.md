# E668: raw transcription origins qualified without changing tokenization

## Plain-language explanation

**Question.** Can we tell exactly which parts of a transcription produced each
character and gap used by our existing software?

**Approach.** Add a separate record alongside the old parser. Preserve every
original character, including comments and layout spaces that the old parser
removes. Record whether a period was actually written in the transcription or
was inserted by the software to represent an interruption by a drawing.

**Findings.** All 16 hand-written test cases and 4,096 generated cases pass.
Both parsers accept 3,471 cases and reject the same 625 malformed cases. An
independent checker verifies 47,414 raw pieces, 42,399 cleaned-character origins
and 13,153 segments. The old cleaned text, segments and gap classifications
remain exactly the same.

**Significance.** We can now examine local transcription evidence without
silently erasing the uncertainty surrounding it. This prepares a careful test
of whether a clear recorded passage was excluded because another part of its
line was uncertain. It supplies no meanings or letter sounds.

**Limitations.** This experiment uses synthetic text only. Its offsets count
Unicode characters inside a preserved raw text field, not physical manuscript
glyphs or byte positions in the original file. A literal period records a
transcriber's decision; it does not prove an actual word boundary.

**Next step.** Separately register an inventory covering all training folios,
retaining all existing records, spellings, exclusions and witness identities.

## Contract and verification

The sidecar partitions the raw field completely into literal characters,
removed layout whitespace, removed permitted annotations, and drawing tags
that emit a synthetic period. Every output character has an origin. Brackets,
braces, their internal punctuation and empty segments retain legacy behavior.
Each segment records its literal raw envelope and the entire raw interval
between neighboring boundaries, which can include adjacent removed metadata.

SOURCE_PERIOD, SOURCE_COMMA, DRAWING_SEPARATOR and LOCUS_EDGE remain distinct.
Plain EVA, contiguous literal spelling and verbatim-between-boundaries are
descriptive fields, not new eligibility rules, physical letter claims or a
lexical-membership oracle. No native corpus, protected text or image was read.

Code and fixtures froze before generation; output froze before independent
audit. The checker imports the unchanged legacy parser but not the sidecar
producer. It checks raw partitions, permitted annotation emissions, Unicode
offsets, origin identities, literal/synthetic boundaries and all segment
descriptors. All four registered predictions pass. Both monitored CPU stages
finish in seconds with no physical disk events. No GPU, Azure or downloads.

[Protocol](../experiments/E668_RAW_ORIGIN_LEDGER_QUALIFICATION_PROTOCOL.md),
audit.
