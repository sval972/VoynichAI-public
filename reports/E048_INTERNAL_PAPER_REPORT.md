# E048 - Evidence-linked internal paper draft

## Plain-language explanation

We now have a readable research-paper draft describing what the experiments actually establish. A symbol can be predictable without its meaning being known. Several ending rules help predict Voynich spellings, but the experiments do not select a unique letter relationship. A computer imitation also produces a similar pattern through an explicit rule; turning that rule off removes the pattern in two tested runs. That explains the program, not the historical manuscript.

The paper is useful because it shows the evidence and the limits together. It includes failed tests, different readings of the same pages, and an example where changing how pages are averaged changes which model appears best. It is not a decipherment or an accepted publication. Independent expert review, a fuller comparison with earlier work, and a release-permissions review remain necessary. Next we will test a different idea: whether the letters within each word could follow one fixed alphabetic order. Failure of that narrow idea would not rule out Hebrew or other forms of anagramming.

## Deliverables and scope

- [Versioned manuscript](../papers/terminal_mechanisms/v0.1/manuscript.md), nine-page PDF, three original numerical figures and [readiness checklist](../papers/terminal_mechanisms/v0.1/READINESS.md).
- [Frozen synthesis protocol](../experiments/E048_synthesis_protocol_v1.md) and 212 exact evidence selectors. No new native aggregate, fitting, image sample, generator run or main-holdout analysis.
- Ten-claim ledger with source values and inference limits, plus seven documentary anchors.
- The final PDF is local and internal. No author list, venue, submission, publication or contact has been initiated.

## Substantive synthesis

The exact generator replay traces link roughly 95% of eligible final-m words to direct terminal edits. Removing the complete lookup produces zero m-ending words in both fixed output trajectories. Removing only four routes sharply reduces their supply. These are implementation-specific whole-run interventions, not matched-word treatment effects or a historical explanation.

Native models now score word termination, so comparisons can include tails of different lengths without supplying the observed word length. All three r/m, l/m and iin/m LINE models improve the registered development means and pass their own layout criteria. The partner-free m control improves mean prediction but fails its four-of-five-fold requirement. No pair-specific or generic-dominance criterion passes jointly. Equal-folio averaging favors r/m over the generic control; pooled character weighting reverses that ordering. The paper retains the primary endpoint and reports the reversal as a limitation.

The proposed contribution is an auditable chain separating observation, normalized prediction, source localization and causal implementation claims. Publication novelty is not established. Existing line-effect literature, reversible transcription units and copying-generator rules are explicitly acknowledged.

## Verification and preservation

The verifier checks all 212 selectors against frozen hashes/values; reconstructs all plot arrays; checks all 22 numerical/decision table rows; resolves every claim link and documentary anchor; and checks the PDF text against every substantive manuscript line. It also checks final PDF/build/source hashes and the nine-page visual QA record. The original 10-page draft and intermediate nine-page draft remain preserved with their renders. Initial document-check failures due to extracted page footers are preserved in setup scripts; they did not change scientific values or the manuscript.

All nine final pages and all three figures were visually inspected. Poppler reported missing fallback display fonts for Symbol/ArialUnicode; no missing glyphs were observed in the embedded-font text or formulas. This is AI layout review, not independent proofreading. [Validation](../results/E048/v1/validation.json) records exact checks and visual QA records inspection scope. The build-time pending flag is superseded by that separate completed QA record, rather than overwritten.

The full Timm-Schinner journal paper remains unread; technical claims cite the pinned source repository. The exact Bowern-Lindemann 2020 preprint and Rozanova-Temerev v1 are distinguished from other versions. No third-party manuscript scan is included. Rights and a safe fresh-output reproduction interface remain unfinished, so the internal package is not represented as release-ready.

## Next decision

Close the bounded terminal-predictor expansion. [E049](../experiments/E049_design_brief.md) tests exact global within-word ordering in fixed transcription representations with positive/negative synthetic controls. This addresses a narrow encoding assumption related to the Hebrew/anagram clue without treating a language ranking as a posterior probability. Continue training-only work and preserve arbitrary-anagram and transcription-unit uncertainty separately.
