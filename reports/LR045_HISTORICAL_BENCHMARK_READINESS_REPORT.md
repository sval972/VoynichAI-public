# LR045 — Historical handwriting benchmark readiness

## Decision

IAM-HistDB is a promising known-script benchmark, but acquisition is **REQUIRES_ACTION**, not ready in this scope. Official search-return text provides partial documentary evidence; full-page requests failed. No dataset, image or labels were acquired, and no native Voynich feature was derived.

## Sources and observations

**Index source summary.** IAM-HistDB lists historical Latin, German and English image/transcription datasets. Its published route asks users to register before downloading and limits use to noncommercial research and teaching.

Source: [official IAM-HistDB index](https://fki.tic.heia-fr.ch/databases/iam-historical-document-database). Evidence is the preserved search return, not a successfully fetched full page.

**Saint Gall source summary.** The source distinguishes a page edition that may differ in spelling, capitalization and punctuation from an image-corresponding line transcription. It advertises main-text line and word locations, omitting some initials and headings. Word locations are withheld from its training partition. A named archive and original partition identifiers are described. Registration and research/teaching conditions apply; stated image and edition permissions come from different custodians. These claims need verification against the actual release documentation before a benchmark.

Source: [official Saint Gall page](https://fki.tic.heia-fr.ch/databases/saint-gall-database). Its documentary totals were not imported as corpus statistics. No transcription snippets, source lexicons or character inventory entered feature design.

The first query returned these official sources. Two full official-page opens timed out. A primary institutional publication abstract [at HES-SO](https://arodes.hes-so.ch/record/11265) returned HTTP 403. Because no eligible full benchmark metadata page was accessible, the declared Parzival fallback query was used. It again identified the registration-dependent IAM-HistDB route; unrelated editions, mirrored datasets and PDF leads were excluded. No retry, guessed endpoint, signup or contact followed. These are network/source-access failures, not observed physical storage faults.

## Registered questions

| Question | Result | Meaning |
|---|---|---|
| D1 provenance and image/transcription availability | PARTIAL_DOCUMENTARY | Official search text describes the historical collection; actual release and manuscript provenance have not been independently checked. |
| D2 annotation conventions | PARTIAL_DOCUMENTARY | Edition and line transcription are distinguished; full abbreviation, Unicode and uncertainty conventions remain unresolved. |
| D3 stated acquisition readiness | REQUIRES_ACTION | Registration is explicitly requested; no resolved archive route or acquired README is retained. |
| D4 intrinsic glyph units or transfer performance | NOT_ESTABLISHED | Transcription and location claims cannot certify physical letters or reader performance. |

Actual budget: **2 queries, 3 opens, 0 finds, 0 ordinary requests, 0 downloads, 0 views**. Four exact web-return files preserve both search results and access failures. No PDF was opened. Source-summary word counts and zero quotation are checked at sealing. These metadata do not demonstrate a transfer result, a native alphabet, a language or a decipherment.

## Plain-language explanation

**Question.** Can we test the visual reader on real historical handwriting whose text is already known?

**Approach.** I checked the original dataset provider for what its labels mean and how its data can be obtained.

**Findings.** A potentially useful collection exists. Some labels describe an edited text, while others describe what is written on the image. That difference matters when judging a reader. The provider asks for registration, and full source pages were inaccessible here.

**Limitations.** We have not downloaded or tested this collection. Even perfectly reading familiar Latin handwriting would not give us the Voynich alphabet or its meaning.

**Next step.** Check a separately registered, open historical dataset route. If usable, freeze its partitions and a small CPU pilot before training. IAM-HistDB remains a documented option requiring a separate access step.
