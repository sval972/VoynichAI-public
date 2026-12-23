_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E020: verified paired readings, but insufficient comparison support

Completed 2026-09-19. [Frozen protocol](../experiments/E020_extraction_protocol_v1.md); [results](../results/E020/v1/results.json); [independent verification](../results/E020/v1/validation.json).

## Plain-language explanation

We tried to turn the historical case files into trustworthy pairs of original and regularized words. The rules deliberately avoid joining text across damage, unsupported editorial changes or line boundaries, and discard possible partial words at each fragment's edges.

The result is a clear limit: **only 23 four-word windows survive**, far below the planned comparison's needs. There are many words in the files, but much less material that meets these particular continuity and alignment rules. Treating file size as usable text would have been misleading.

Translation handling uncovered another issue. The phrase links resolve to the intended local elements, but 17 files use a translation declaration without a matching local header ID. Our frozen rule rejects those cases. We did not repair source metadata, ignore the missing declarations or lower the support threshold after seeing the counts.

A second implementation reconstructed every retained word, excluded span, source event and support count. All 176 scientific tests pass. The rules were implemented correctly; their research-readiness checks failed. This does not mean Casebooks is unusable in general. It means this small sample and deliberately strict extraction cannot yet support the intended fixed-budget experiment. No new predictor was trained and no new Voynich language claim follows.

## Source and role audit

The same 256 E019 files and immutable repository revision are used. No new source, source replacement, normalization or Voynich holdout access. E019's old division-only gate remains failed; E020 declared a new rule covering both division pairs and foreign/seg phrase pairs before execution.

All 24 original/translation links have supported ordered endpoint types and locally resolvable target IDs. Five division-pair cases satisfy the header-declaration check. Nineteen phrase links in 17 cases have `decls="#translation"` on the translation element without a local header XML ID `translation`. Those 17 cases fail the frozen role gate; 239 cases proceed. This is a specific local referential-integrity finding, not proof that the displayed translations are wrong. The raw XML and every failed declaration remain preserved. We have neither amended the source nor contacted its editors.

Five translation divisions are omitted from reconstructed readings in the accepted cases. The phrase translations in rejected cases are not incorporated into any extracted reading. Role errors, link targets, declarations and omission hashes are saved in full. A later source policy might use explicit local links differently, but it must be newly declared; E020's role gate cannot be retroactively passed.

## Frozen extraction and coverage losses

Within accepted cases, source text retains exact case and Unicode. Permitted original/regularized choices select the original branch and a unique non-gloss regularization, or keep the original on both sides for a gloss-only choice. Choices that change the whitespace-token topology become barriers. Corrections, uncertain/supplied/deleted/added text and unsupported markup also create barriers. Each physical line or other declared layout marker breaks continuity.

Every block loses its first and last token to avoid possible fragments. Interior pairs must consist entirely of letters, combining marks or private-use codepoints in both readings. Punctuation, digits and other symbols are never stripped to make a token qualify; the token is excluded and breaks the run. This is a strong, selective rule, not a claim about the true historical word boundaries or best possible transcription.

| Stage | Count |
|---|---:|
| Cases parsed and inventoried | 256 |
| Cases passing role validation | 239 |
| Reconstructed text blocks, including whitespace-only | 2,003 |
| Blocks with at least one token | 1,056 |
| Paired token positions before trimming/filtering | 3,913 |
| Eligible interior paired tokens | 1,072 |
| Eligible pairs whose readings differ | 99 |
| Consecutive eligible runs | 660 |
| Eligible tokens in accepted E019 source groups | 944 |
| Group-supported tokens left in short-run tails | 852 |
| Tokens assigned to four-word windows | 92 |
| Nonoverlapping four-word windows | **23** |

There are 1,938 token positions marked as block edges and 1,756 with nonlexical codepoints. These reasons overlap and must not be added as disjoint losses. Some source text was already omitted at an earlier role/markup barrier, so the 3,913-token count is not a raw corpus word total. Of the 944 grouped eligible tokens, 852 occur in discarded tails of runs; the arithmetic 944 = 4 x 23 + 852 verifies exact window coverage.


## Editorial choices retained and rejected

| Encountered choice decision | Count |
|---|---:|
| Use unique non-gloss regularization | 337 |
| Preserve original on both sides; unused gloss retained in audit | 191 |
| Reject changed whitespace topology | 109 |
| Reject unsupported choice family, including corrections | 29 |
| Reject unsupported branch descendants | 52 |
| Reject certainty attributes | 2 |

These 720 encountered choices are fewer than E019's 848 because failed-role cases and skipped subtrees are excluded before this stage. The table is not an exhaustive count of every potential abbreviation in the edition. Some accepted choices never supply a retained interior word. Ninety-nine changed eligible pairs describe this selected corpus, not an estimated causal abbreviation effect. Regularization combines spelling, letter forms, abbreviations and other editorial choices.

Barrier counts and every excluded source path are in the [summary](../results/E020/v1/summary.json) and public inventory. Full paired events, blocks, token spans, runs and windows remain in ignored `data/processed/E020/v1/`, pinned by the result manifest. Public artifacts use hashes and source paths rather than redistributing full historical readings.

## All prospective gates fail

| Gate | Requirement | Outcome |
|---|---|---|
| S1 source roles | All 256 cases pass the declared role audit | 239 pass; **fail** |
| S2 short-window support | At least 256 windows across at least 10 physical groups | 23 windows / 18 groups; **fail** |
| S3 prediction support | Each of five source-group folds has at least 512 fitting / 64 evaluation windows, with group minima | 16-20 fitting / 3-7 evaluation windows; **all five fail** |

No smaller-budget fallback, overlapping windows, newly joined lines, substituted source, threshold reduction or predictive fitting was performed. Passing the group-count part alone is not enough. The sample represents selected case questions with dates, names, symbols and short lines; the frozen treatment is particularly costly for that material.

## Verification and research consequence

A separate ElementTree implementation reconstructs every role and declaration, paired text/omission/barrier event, choice decision, block, token span, eligible run and four-word window. It independently regenerates the public hash inventory, five group folds, all coverage totals and failed gates. All 176 scientific tests and earlier source/code/report hashes pass. There was no numerical failure or protocol deviation. Runtime was 1.18 seconds after prior preservation checks; no GPU/Azure, new package or background job.

Audit canonical v1 with `python tools/verify_casebooks_readings.py`; repeat verification preserves the original validation log. E019's acquisition failure and repaired manifest remain unchanged.

The next decision should consider the cost of source expansion versus a separately justified source-boundary policy. Do not keep relaxing rules until a desired historical prediction result appears. No comparative predictive result from Casebooks has yet been inspected, and E011/E017 models remain fixed. Before spending more acquisition effort, consolidate which structural findings are already supported, what prior work has established, and what a defensible methods paper would still need. This support failure belongs in that evidence record.
