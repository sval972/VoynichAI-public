# E739 — Corridor definitions are clearer; physical measurement truth remains open

16 October2026. Three exact documents,4318bytes/60lines, fully read and audited.
No source transcription, measurement/validation table, code or image opened.

## Documentary findings

**Codebook.** A corridor is uninterrupted writing within one physical line. Its
graphic-boundary convention uses the IVTFF `<->` marker. Final/initial contrasts
subtract the mean length of other tokens in the same corridor; the specificity
contrast compares illustration boundaries with ordinary line boundaries. This is
an operational definition, not a verified word or glyph alphabet.
Source, lines5–21.

**Source data.** The two advertised inputs are ZL3a and ZL3b editions. Their hashes
are stated; the ZL3b hash exactly matches our existing download metadata. The
document reiterates that statistical image analysis starts from intermediate
geometry rather than reproducing original facsimile extraction. It says the
author did not identify explicit permission to redistribute source transcriptions.
Source, lines3–18.

**Validation instructions.** The requested manual checks concern row-center
location, corridor count and principal boundary placement. They instruct reviewers
not to use automatic quality class as a decision criterion, and conditionally
request agreement if a second annotator evaluates a subsample. They do not state
the actual annotator identities, number or blinding. Contact sheets are excluded.
Source, lines6–15.

Attribution: Rubén Molano Gómez, corridor-study reproducibility packagev1.0.0,
[Zenodo22023334](https://zenodo.org/records/22023334), documentation CC BY4.0.
These summaries describe documentation, not verified implementation or results.

## Interpretation and decisions

P1 exact extraction/anchors passes. P2 remains NOT_READY for a physical
image-to-glyph comparison: these documents do not bind exact image objects,
coordinate scale/crop, word-to-ink correspondence or glyph-width extraction.
P3 is partial: it establishes the requested validation tasks but not independent
annotators, actual agreement or accuracy. The heading “independent validation”
is not itself evidence of operational independence or blinding.

ZL3a and ZL3b are editions of the same transcription lineage. Treating them as
two independent witnesses would overstate replication. The exact ZL3b metadata
match also means shared inputs with our study, not fresh independent evidence.
No file was replaced or text reopened to make that comparison.

There is an unresolved documentation difference about rights: our existing source
manifest records CC0 per a maintainer page, while this package's author says no
explicit redistribution license was identified. We preserve both statements.
This review does not re-check or settle the underlying terms and does not silently
revise the original metadata. Publication rights were already unresolved.

The manual tasks check physical layout, not literal letters, language, sound
values or plant names. Even perfect task agreement would not turn operational
transcription units into a decoded alphabet. Public sample counts and example
folio names are quarantined documentary exposure, not experimental data.

## Verification

An independent raw ZIP-header/zlib checker confirms all3 exact member byte
streams, CRC32/SHA256, all60 numbered LF lines and8 source anchors. It shares
zlib with the underlying extraction library but imports no producer or zipfile
helpers. Existing ZL metadata is unchanged. Both guards finish without physical
storage faults; CPU seconds only, no network/GPU/Azure/reset.

## Plain-language explanation

**Question.** What exactly does the new study measure and manually check?

**Approach.** Read its codebook, input-source notes and checking instructions.

**Finding.** It studies writing segments and their beginnings/endings. Its human
checks concern where rows and drawing interruptions are, rather than what letters
say. One source text is exactly the version already in our project; another is an
earlier edition of the same transcription lineage.

**Significance and limits.** We now understand its stated question more precisely,
but cannot certify its measurements from these documents. We also cannot count
shared text editions as independent evidence or treat layout checking as reading.

**Next step.** Review the exact image-analysis and input-parser source statically,
without running it or opening native tables, to determine which measurements are
actually supplied versus derived from transcription. Then decide whether a new
empirical question has sufficiently traceable inputs.

[Protocol](../experiments/E739_CORRIDOR_MEASUREMENT_DOCUMENTS_PROTOCOL.md) ·
Independent audit ·
Source-metadata comparison.
