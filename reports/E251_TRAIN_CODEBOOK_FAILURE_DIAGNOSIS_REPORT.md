# E251 — Fixed-table failures mostly involve ordinary table characters in illegal combinations

2026-10-04. Both registered descriptive predictions and all seven integrity gates pass. **97.48–99.89%ofunsupported token occurrences contain only characters already in the fixed modern codebooks.** Failures span42–45TRAINphysical folio groups. Rare absent characters therefore do not account for most of E205's fixed-table coverage failures.

This sharpens the literal syntax mismatch; it does not establish physical glyph units, a historical encoding or a translation, and does not reject every homophonic/cipher family. E205's strict all-token gates remain failed. No token/table repair or exception removal was applied.

## Question, frozen sources and categories

We diagnose exactly4479literal words with both preserved modern books:8958word/bookrecords. These derive only from the same six already exposed E205row-reference archives of E180TRAINtokens,69716row-view occurrences/four distinct layouts. ITsplit/join are aliases of strict, not additional evidence. Source versions, words, witness/spacing policies, originalrows/positions/provenance and all47TRAINgroup denominators remain unchanged. No validation/test/CAL/FINAL/globalmanuscripttext or newimageentered.

Four exclusive categories are fixed before outcomes. SUPPORTEDhas a complete legal parse. OUTSIDE_CHARACTER_INVENTORYhas no complete parse and contains a literal codepoint absent from the book's glyph strings. KNOWN_CHARACTERS_BLOCKED_AT_STARThas only known characters but no legal component prefix. KNOWN_CHARACTERS_DEAD_ENDhas a reachable legal prefix but no complete parse. Every reachablecut, longest reachableprefix, untouched remainingsuffix and absent-characterposition is saved; these are diagnoses, not proposed deletions or substitutions.

The character inventory concerns transliteration codepoints, not established physical glyphs or sounds. For example the recorded absent b/j/u/zsymbols are transcription characters; these are not identified Latin/Hebrew sound values. Presence of a codepoint somewhere in a table does not permit every sequence containing it.

## Complete failure counts

Each row retains its own eligible archived denominator. Failedgroups/eligiblegroups applies to this view's original archive; all47physical TRAINgroups, including zero-support groups, remain in group_summary.json. Counts acrossviews overlap and are not independent samples.

| View | Book | Failed /archived tokens | Contains absent character | Known chars, blocked start | Known chars, dead end | Known-char share of failures | Failed /eligible groups |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL_strict-v1 | v1 | 238 /5682 | 6 | 166 | 66 | 97.48% | 42 /43 |
| ZL_strict-v1 | v2 | 300 /5682 | 6 | 166 | 128 | 98.00% | 43 /43 |
| ZL_uncertain-split-v1 | v1 | 599 /11044 | 9 | 452 | 138 | 98.50% | 45 /45 |
| ZL_uncertain-split-v1 | v2 | 718 /11044 | 9 | 452 | 257 | 98.75% | 45 /45 |
| ZL_uncertain-join-v1 | v1 | 419 /10237 | 9 | 280 | 130 | 97.85% | 44 /45 |
| ZL_uncertain-join-v1 | v2 | 516 /10237 | 9 | 280 | 227 | 98.26% | 45 /45 |
| IT_strict-v1 | v1 | 747 /14251 | 1 | 506 | 240 | 99.87% | 45 /45 |
| IT_strict-v1 | v2 | 913 /14251 | 1 | 506 | 406 | 99.89% | 45 /45 |

Both predictions pass in every distinct view/book: at least one known-character syntax failure, and failure coverage across more than one physical group. In fact almost all failures have known characters and are widely distributed. This is an adaptive descriptive diagnosis, not a new heldout significance result, a cross-witness causal comparison or an estimate of manuscript-wide failure rates.

The classification cannot determine whether a particular failure reflects a wrong writing grammar, different physical units, a transcription reading, word boundaries or some other cause. It rules out explaining most failures merely by the absence of rare literal characters from these exact tables. A change of letter labels cannot fix these syntax failures; E205already verified that invariance.

## Independent evidence and preserved corrections

All57overlapping source-free fixtures pass. Production uses bounded substring lookups and counts distinct labelled edges; the independent auditor iterates literal codewords and propagates prefix path counts. It rebuilds bothbooks from E201source rows. All8958diagnoses exactly match independent counts/cuts/categories and all17916original author/reversed graphs. All2668ordinary/snowman controls remain supported/outside-inventory respectively.

Every originalrow-reference dictionary, originalrole/fold/page/position/order,69716row-view occurrences, every supported/failed denominator, alias and all47group counts match. Original E205rawtable/card histories and deduplicated graph edges are not conflated. Path counts are neither distinct complete texts nor probabilities.

Two audit versions are preserved. Version1was registered but not run; its repeated archive hashing was replaced by a separately frozen resource-only version2before primaryoutputs. Version2then stopped before native classification on a multiplication typo:4479*2was written8948instead of8958. The primary correctly generated all8958records. Version3corrects only the declared count/countlabels and repeats the complete independent audit. Original protocols/code, failed guard/log and every primary output are preserved byte-for-byte. No source, category, gate, prediction or token changed.

Guarded primary10.58s/audit5.65min; all prior seals and correction snapshots exact, no physical storage events. No GPU, Azure, reset, researcher contact or publication.

## Research decision and next step

Keep the native fixed-book lane unaccepted. More hidden-key search or rare-symbol patching cannot resolve most of these exact syntax failures. Use the preserved word and row locator inventory to define a new independently sourced writing-unit/grammar or image-review question. Any future case selection/physical interpretation needs its own fixed protocol and must preserve uncertainties rather than make a tuned table repair. E249practice key recovery and E250pruning capacity remain separate from this native observation.

## Plain-language explanation

**Question.** Why can the modern practice-cipher tables not read some Voynich training words? Is it mostly because a few unusual characters are missing?

**Approach.** We kept every stored word unchanged and checked where a legal table reading stops. We separated absent characters from combinations the tables cannot produce. Another program checked all counts and locations.

**Findings.** Almost all failures use characters that the tables already contain. The failures also occur across many manuscript pages, so they are not confined to one small area.

**Limitations.** A transcription character is not necessarily one historical letter. We cannot yet say whether these failures come from writing rules, transcription or boundaries. This result does not translate the manuscript.

**Next step.** Use the preserved failure locations to ask a specific writing-system or image-evidence question, while keeping the original text and uncertainty intact.

[Protocol](../experiments/E251_TRAIN_codebook_failure_protocol_v1.md), all word diagnoses, view summaries, group denominators, [complete audit](../results/E251/v1/validation.json).
