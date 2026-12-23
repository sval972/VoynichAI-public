# E054 v1 - Source-preserving control-text layers

Frozen 2026-09-22 before full text-layer extraction. Use only the20 E053 scoped book files and their inventory/sample records. Pre-freeze grammar inspection enumerated XML child types and type attributes, not lexical statistics. No new download, token normalization, repetition statistic, language score or native text access. This is parser engineering and source fidelity, not a linguistic experiment.

## Common records

Each verse record carries language slot, source edition/book/verse ID, source file/hash/declared encoding, decoded-source start/end offsets and original raw block. Derived text is explicitly a layer, not a replacement source. Preserve notes, variants, metadata and layout markers in separate events. Every emitted text fragment or excluded annotation has provenance. Duplicate verse IDs, unsupported grammar or malformed structures stop extraction; save the failure and completed books without silently dropping a verse. No forced cross-edition alignment.

## Hebrew OSIS layer

Only direct children of verse are base w, seg and note. Base w may contain only seg type x-large. Preserve all w attributes, original XML, original text including morphology slashes, source word ID, ketiv flag and morphology-language prefix (H/A/other/unknown). Join base word text with one ASCII space only for the named editor-word display layer; word records remain primary. Do not remove slashes, marks, final forms or normalize Unicode. Segments outside words (x-maqqef, x-paseq, x-pe, x-reversednun, x-samekh, x-sof-pasuq) are preserved as ordered boundary/layout events with their exact text, never added as lexical words. A base-word x-large segment remains lexical text with annotation preserved.

All direct notes, including exegesis/alternative/variant and child catchWord/rdg, remain in a separate ledger. Do not flatten their descendant w into the base. Preserve every alternative reading and its attributes without selecting it over the base ketiv. Note grammar: note may have catchWord and rdg; rdg may have w and seg; all strings/attributes are preserved. Mixed-language A morphology is retained and flagged, not excluded or relabeled. Validate every direct base word source ID if present; do not invent missing IDs.

## USFM layer (Arabic/English)

Book/chapter/verse anchors must reproduce E053 inventories. Scope verse blocks from a line-start verse marker to the next verse or chapter marker, retaining exact raw offsets. Front matter/title/header content is outside the verse layer and gets a block-exclusion inventory. Inside a verse, ordinary text is emitted unchanged. Supported paragraph markers p,q1,q2,b,m,nb become named separator events; any marker-delimiter space is consumed explicitly. Section s1 content through its newline is excluded as a heading event.

Word wrappers w and +w retain their literal surface before an optional attribute pipe; attributes and wrappers are events, not text. Closing wrappers consume no following text/space, preserving punctuation and apostrophes crossing boundaries. bk style wrappers preserve inner text and are stack-validated. Footnote f through f* is excluded as one raw event; its inner fr/ft fields and paired w,+w,+wh,bk markers must be recognized and balanced. Nested footnotes, mismatched word/style closers, unknown markers or a backslash not forming a supported marker fail closed. Verse/chapter labels are never emitted. No broad backslash stripping, script-based censorship, lowercasing or whitespace token splitting.

Derived USFM text concatenates emitted literal fragments and explicit paragraph separators in source order. Preserve source offsets for literal/word-surface fragments and exact excluded spans. Script inventories may flag suspicious residual foreign-script text for later review; they must not silently remove it. No claim that script filtering proves semantic correctness.

## Latin HTML layer

Decode only as declared Windows-1252. Use each explicit brace-labeled verse through its following BR marker as the raw verse block; reproduce all E053 IDs. Exclude the numeric brace label and BR wrapper as structure. Parse the intervening HTML with named A/B/FONT inline tags only if present; decode character references using HTML semantics. Reject other verse-inline tags. Retain raw markup/offsets and the decoded text. No ligature expansion, casefolding, apostrophe deletion or i/j/u/v merging. Outside-verse content is inventoried separately.

## Verification and outputs

Before full extraction, tests cover English Hebrew footnotes, Hebrew English notes/qere, word wrappers next to apostrophes, nested note metadata, x-large segments, slashes, maqaf/paragraph events, Aramaic flags, HTML entities/ligatures, unknown/malformed markers, duplicates and chapter boundaries. Use all40 frozen E053 samples as fixture inputs without treating them as independent evaluation. Preserve every final verse, base word/event and outside-verse span; gzip JSONL allowed, no raw replacement.

Independent verification reconstructs all main-text and exclusion decisions with separate scoped parsing logic, checks offsets/raw source slices, base-word membership, complete verse IDs and source hashes, preserved alternatives, and exact frozen sample expectations. Count parser records/coverage and annotation/script alerts only; no classifier features or language distances. All prior seals must pass. Target local CPU<2minutes and artifacts<100MB, checkpoint each book. Unknown grammar is an explicit failed version, not an invitation to discard difficult passages. A separately documented parser revision may address source evidence while preserving prior outputs.

After extraction, benchmark-ready remains false until a frozen token/orthography variant and book-level split/calibration protocol. Text-only readiness never claims manuscript glyph fidelity. Plain-language report and complete failure/exclusion ledger required.
