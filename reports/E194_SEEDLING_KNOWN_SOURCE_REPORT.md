_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E194 — Repetition patterns help known-source ranking; absent-source acceptance fails

2026-10-04. Frozen recovered-source calibration, not a Voynich language identification or exact2016replication.

## Question, source and exposure

Using the historically pinned SeedLing archive, does the published repeated-letter partition statistic identify known source groups better than word length alone? Can its nearest-distance score distinguish known groups from cases with the correct group removed?

All388source files and360literal filename base IDs/variants remain separate. E193's already exposed first-four-line prefix contains translation content in inspected samples. E194 explicitly pooled that permitted prefix with the permitted reference body before opening CAL, leaving E193's original roles/counts/failed nonempty diagnostic unchanged. Queries use only previously frozen CAL byte ranges; no FINAL/native/old image-heldout text or pixels were opened. All388CAL ranges strictly decode asUTF8, but eight are empty under the frozen line allocation. They remain in the nominal denominator.360IDs are metadata groups, not certified360independent languages.

Two preregistered token views retain literal whitespace tokens or use NFC/lowercase Unicode letter runs with attached marks. No additional normalization/selection/threshold search. The unchanged Hauer/Kondrak2016CCBY-SA4.0 ProbDist.pm computed every pattern and sorted-frequency feature with removalregexempty/threshold0. The pattern's >50codepoint exclusion is retained; word-length masses come from that same retained pattern population. Frequencies retain all token characters. Clean token serialization has oneASCIIspace between words and a finalLF; this differs from unknown original preprocessing and split units.

Nearest decisions retain all references within absolute1e-12of the finite minimum. One tied baseID gives a unique groupdecision; multiple baseIDs or nofinitecandidate is unresolved. Absent-source tests remove every reference sharing the query'sbaseID, including all variants. No lexical identity or decoded character/sound is used by these invariant scores.

## All six fixed configurations

Accuracy uses all388nominalqueries; unscorable/tied/wrong cases count incorrect. Everyconfiguration has380scorablequeries. Equal-base-ID macros weight each metadata group equally rather than each file.

| View | Method | Unique correct base IDs | Unique correct documents | Nominal accuracy % | Equal-ID macro % | Eligible absence cases | Max known nearest distance | Min absent nearest distance | Absence gate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| LITERAL_WS | ORIGINAL_PATTERN | 334 | 324 | 86.082474 | 86.805556 | 367 | 0.662437461970 | 0.019989851537 | FAIL |
| LITERAL_WS | ORIGINAL_FREQUENCY | 87 | 84 | 22.422680 | 22.175926 | 367 | 0.024429776855 | 0.001231257995 | FAIL |
| LITERAL_WS | LENGTH_ONLY | 263 | 250 | 67.783505 | 67.962963 | 367 | 0.065685968986 | 0.004163243890 | FAIL |
| LETTER_RUN_NFC_LOWER | ORIGINAL_PATTERN | 329 | 318 | 84.793814 | 85.694444 | 369 | 0.647484745043 | 0.014072521776 | FAIL |
| LETTER_RUN_NFC_LOWER | ORIGINAL_FREQUENCY | 253 | 245 | 65.206186 | 64.861111 | 369 | 0.027199781795 | 0.001029049508 | FAIL |
| LETTER_RUN_NFC_LOWER | LENGTH_ONLY | 271 | 261 | 69.845361 | 70.925926 | 369 | 0.061081638353 | 0.003888016701 | FAIL |

The primary LETTER_RUN_NFC_LOWER/ORIGINAL_PATTERN recognizes329/388base-ID queries,84.793814%, passing the predeclared80%known-source target. Its word-length diagnostic recognizes271/388,69.845361%. This is a net58additional correct queries; paired disagreement below records both directions. Both pattern configurations pass80%; no configuration was selected on CAL. Sorted-frequency accuracy changes substantially across the two fixed preprocessing views, from87/388literal to253/388letter-run queries. These comparisons are descriptive of entire declared views, not isolated causal estimates of punctuation, case or diacritics.

## Pattern-versus-length decisions

| View | Same unique decisions | Both unresolved | Pattern correct / length wrong | Length correct / pattern wrong |
|---|---:|---:|---:|---:|
| LITERAL_WS | 246 | 8 | 92 | 21 |
| LETTER_RUN_NFC_LOWER | 264 | 8 | 74 | 16 |

**Observation:** repeated-letter information improves these broad same-source decisions beyond retained-population word length alone. **Inference:** the published pattern statistic has useful controlled recognition signal in this recovered corpus; it is not wholly a word-length statistic. This does not contradict E061's high pattern/length agreement on its narrower already-exposed four-language Bible controls. Different sources, coverage and preprocessing answer different questions; E061's24acceptance failures remain unchanged. Neither agreement nor disagreement quantifies a semantic or Hebrew-specific cause.

## Known-absent-source gate and interpretation

Eligibility is fixed: strict query decoding, at least100viewtokens, supported reference/query features and finite known/absent comparisons. Missing/short support is listed for every query, not silently discarded. Allsix configurations have at least300eligiblequeries, but none has all eligible closed decisions uniquely correct or strict max-known/min-absent separation. Every absence gate FAILS, all thresholds remain unavailable. The primary max-known nearest distance is about.6475while some absent-group nearest distance is about.0141. These are extrema over different cases, not a calibrated probability.

A useful nearest-candidate rank is therefore not a reliable rule for deciding whether the actual source is represented. A close match alone cannot justify calling Voynich Hebrew, any other language or even language. This same-source/genre calibration does not certify recognition across centuries or scribal systems. Related orthographic variants and translations of the same UDHR are dependent evidence. No trial decipherment, native rank, character key, translation or sounds were computed.

The388archive files, eight short/empty-query members and380scorablequeries are consistent with the later paper's count, but exact identities of its exclusions, original normalization and split boundaries remain undocumented. The numeric resemblance of our accuracy to the reported85.5%pattern result is not proof of exact reproduction.

## Verification and preservation

All37scientific fixtures pass, including fixed tie/absence policy, Decimal score examples and preserved original probability references. Independently reconstructed raw byte ranges and Unicode token loops reproduce all388records and1,552serialized inputs/original feature cases. Integer counts reconstruct original module features within1e-12. A separate scalar math.fsum/sqrt implementation verifies all903,264matrix values and infinity cases, maximumdistance difference below3e-15, far inside the frozen1e-12limit. Every tie/group decision, rank, eligibility reason, summary and predicate agrees. Original module/source/runtime hashes and prior seals pass.


## Plain-language explanation

**Question.** Can the old study's repeated-letter method recognize texts whose source labels we already know, and does a close match tell us when the real source is missing?

**Approach.** We compared reserved passages against earlier portions of the recovered multilingual files. We kept two fixed ways of preparing words and compared repeated-letter shapes, character-frequency shapes and word length. We also removed the correct source group and retained every answer.

**Findings.** The main repeated-letter method got about85%of the388source-group questions right, versus about70%using word length alone. So repeated-letter structure adds useful information here. But all six configurations failed the rule for reliably separating genuine source matches from misleading close matches when the right source is absent.

**Limits.** These are modern translations of one document, and some source groups are related variants. The exact earlier preparation is unknown. A best match still does not establish the language of an unknown manuscript, and none of this reads a Voynich word.

**Next step.** Preserve the improved source audit and failed absence gates. Use independently justified historical/mechanism/glyph or known-answer evidence for further decipherment work; do not tune a threshold or normalization on these exposed queries to produce an attractive Voynich label. Separately register any untouched-source evaluation before opening it.

[Protocol](../experiments/E194_seedling_known_source_protocol_v1.md), all configurations/rows, summary, [independent validation](../results/E194/v1/validation.json), [reference preparation](E193_SEEDLING_REFERENCE_QUALIFICATION_REPORT.md), [earlier controls](E061_ORIGINAL_METRIC_CONTROL_REPORT.md).
