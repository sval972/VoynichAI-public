# E099 — BiblIA transcription policy recovered

Completed 2026-09-28, America/Chicago. Documentary result; no new Voynich computation, language identification, or translation.

## Plain-language explanation

We wanted to know whether historical Hebrew handwriting could provide a fair comparison for the Voynich ending-letter clue. We recovered and read the previously inaccessible paper describing a candidate dataset. It now explains many transcription choices, but still leaves the crucial treatment of unusual ending-letter shapes unclear.

Why this matters: a transcription is an interpretation of handwriting. If it standardizes a strange shape, calculations on its letters might measure the editor's choices rather than the scribe's habits. Finding the rules is progress, but it does not establish that Voynich is Hebrew. Our next step is a small audit of the already saved examples and their markup, without turning them into a representative historical frequency sample.

## Source, scope and recovery

[Protocol](../experiments/E099_biblia_policy_protocol_v1.md) and [registration](../data/metadata/E099_preregistration.json) preceded discovery. Eight search queries, eight distinct web opens, and eleven raw HTTP requests were used; acquisition ledger preserves every body, response and hash. Total raw bodies: 17,788,766 bytes, below the 20 MB cap. No bulk dataset, new standalone manuscript image, OCR, GPU, Azure, native statistics or author contact.

OpenAlex and Semantic Scholar supplied a repository identifier. Their open-access metadata was a discovery lead, not evidence about transcription rules. The web reader denied the HAL landing page, but ordinary requests later retrieved its HTML and its advertised download without solving a challenge or altering access controls. The [HAL v1 record](https://hal.science/hal-04937186v1) identifies an author-produced file, deposited 9 February 2025. The seven-page PDF identifies the 2021 conference paper and DOI [10.1145/3476887.3476896](https://doi.org/10.1145/3476887.3476896). We have not established byte identity with the publisher copy.

Raw PDF SHA-256: `a2c2e4b148cecc4b8b113ffab9b0867ab98b4f42cde82cb95034cb909fa4ab7b`. All seven pages were read; pages 2–4 were rendered and visually inspected. Figures 1–8 are logged as external documentary exposure, not new native holdout exposure. The page ledger and claim anchors preserve exact provenance.

## What the paper establishes

| Checklist | Evidence and remaining gap | Status |
|---|---|---|
| P1 final identities | Page 2 names 22 ordinary plus five final forms; exceptional-position treatment is unspecified. | Partial |
| P2 graphic conventions | Pages 2–3 preserve the aleph-lamed ligature, omit vocalization, leave abbreviations unexpanded, and mark fillers/deletions. General allograph policy remains incomplete. | Partial |
| P3 uncertainty/corrections | Additions and overwriting have notation; undecipherable overwritten material becomes a space. General uncertainty handling is not established. | Partial |
| P4 human review | Page 4 describes standard-Bible alignment followed by manual correction. This supports human review, not independent glyph fidelity. | Supported |
| P5 deposit linkage | Page 4 links record 5167263; its preserved README identifies version 1.0 and this paper. | Supported |
| P6 metadata | Hebrew/Aramaic and regional scripts are described; no per-line language audit. | Partial |
| P7 terms | Page 4 explicitly leaves BAV image licensing unspecified. Paper, annotation and image terms remain separate. | Partial |

These are judgments from reviewed material, not proof that further guidelines do not exist. The policy ledger distinguishes each observation from its limitation.

## Consequence for our research

**G3 remains unknown:** inventory names and correction markup do not establish how atypical final forms were transcribed. **G5 remains unknown** for the original mixed BnF/BAV candidate. All six E083 gate statuses are retained; readiness records no pass upgrade. Existing BnF-specific evidence is not silently substituted for the whole candidate.

The standard-text alignment procedure gives us a concrete provenance question to investigate. It is not evidence that the final manual transcriptions are wrong. Likewise, visually marked fillers make a markup-aware audit worthwhile; they do not establish the origin of Voynich end-position effects.

Our conditional final-symbol results in E084/E094/E095 remain mathematical statements under explicit assumptions. This paper does not justify replacing those assumptions with historical facts, selecting a Hebrew key, or reopening native holdouts.

## Inconsistencies preserved

The HAL abstract reports 212 images; the PDF abstract reports 202. Its BnF prose gives 143 images/87 manuscripts, while Table 1 gives 132/81, agreeing with the pinned deposit inventory. Table 2's thirteenth-century manuscript cells are 18 and 2 with a printed total of 29. HAL supplies a six-page range while the recovered file contains seven pages. These discrepancies were checked against the rendered table where applicable and retained rather than silently repaired. They prevent treating repository summaries or paper prose as a replacement catalogue.

## Verification and operations

Validation independently checks the raw hashes, request/byte caps, pre-acquisition registration, PDF identity/page count, all page derivatives, sixteen exact anchors, render hashes, seven policy entries, unchanged readiness and all 5,785 prior unique artifact hashes. Documentary judgments and paleography are not machine-certified. No scientific analysis code changed, so no new statistical test suite was needed.

The first documentary builder failed on Windows CRLF versus LF matching. Its partial output and failure and original code remain preserved; v2 uses exact raw-text offsets. A shell parsing failure and a missing optional local filename are also documented. Neither affected source acquisition or scientific results. No raw source was replaced.

## Next step

[E100 design brief](../experiments/E100_design_brief.md): register a bounded concordance audit using only the two already retained BiblIA XML samples and existing linked image. Inspect how documentary markup survives export before designing any new corpus view. Report uncertainty and coverage explicitly; do not run terminal-form prevalence comparisons or relax G3/G5. This is preparation for a defensible historical control, not a decipherment claim.
