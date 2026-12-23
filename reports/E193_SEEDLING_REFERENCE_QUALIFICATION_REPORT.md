_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E193 — Reference text qualified; eight short files and header assumption retained

2026-10-04. Corpus qualification, no language ranking or native text access.

## Question, frozen roles and actual exposure

E192 recovered the historical SeedLing source candidate. Before any translation decoding, E193 assigned every byte of each of its388regular payloads to a fixed role. First min(4,total) raw LF-terminated lines were assigned DOCUMENTARY_HEADER_REFERENCE, then remaining body lines were split into first floor66% REFERENCE_TRAIN, next floor17% CAL_CLOSED and remainder FINAL_CLOSED. This is an ordered line split, not a reproduction of an unknown original split by words or characters. All filenames/base-ID variants, byte boundaries/hashes and source uncertainty remain separate.

Only the allocated first-four-line reference prefix and REFERENCE_TRAIN ranges were decoded, using strict UTF8. No CAL/FINAL strings, word counts, character counts or features were decoded or computed. These range allocations are immutable. Two fixed views are LITERAL_WS (Unicode whitespace split with case/marks/finals retained) and LETTER_RUN_NFC_LOWER (NFC then lowercase; contiguous letters with attached marks; other characters delimit). No final folding, vowel removal, NFKC, transliteration, variant merging or long-word removal occurred.

## Complete reference counts

| View | Nonempty member records | Tokens | Token codepoints | Tokens longer than50 |
|---|---:|---:|---:|---:|
| LITERAL_WS | 380 | 376952 | 2048594 | 215 |
| LETTER_RUN_NFC_LOWER | 380 | 388713 | 1965401 | 68 |

All388allowed-range decodings pass strict UTF8 and exact re-encoding. Both views have380nonempty REFERENCE_TRAIN records. The declared all-reference-nonempty readiness diagnostic therefore FAILS; no file was dropped to turn it into a pass. Counts above exclude the allocated first-four-line prefix, whose literal text is separately preserved. Python3.12.14/Unicode15.0.0 fix normalization semantics.

## Eight empty-reference records and documentary mismatch

| Member | Raw LF lines | Body lines | Allocated reference-body tokens |
|---|---:|---:|---:|
| udhr-nku.txt | 1 | 0 | 0 |
| udhr-tzm_tfng.txt | 1 | 0 | 0 |
| udhr-tgl_tglg.txt | 1 | 0 | 0 |
| udhr-chr.txt | 3 | 0 | 0 |
| udhr-pbu.txt | 3 | 0 | 0 |
| udhr-dzo.txt | 1 | 0 | 0 |
| udhr-khk_mong.txt | 1 | 0 | 0 |
| udhr-taj.txt | 3 | 0 | 0 |

The eight empty bodies have one to three source lines, rather than invalid UTF8. One is only a newline; others contain short texts, and some include literal unknown markers. Their source bytes and allocated-prefix text remain preserved. Hauer reports eight formatting exclusions and380entries, so these short members are plausible candidates for those exclusions. This is an inference from matching counts and short format, not documentary identification of the original eight; no exclusion list was supplied by the authors here.

Inspection of permitted first-four-line reference samples for English, Hebrew, Arabic and German shows titles/preamble translation content, not the original metadata header described in the SeedLing paper. **Observation:** the archived translations are not uniformly in the presumed original four-metadata-line form. **Limit:** the DOCUMENTARY_HEADER_REFERENCE label is an allocation name, not verified header semantics. Its translation content is already exposed reference material. No boundaries were reassigned or closed text opened. A future experiment may explicitly combine the two already permitted adjacent reference ranges, documenting that change; original E193 counts and failed readiness stay unchanged.

Filename metadata groups360base IDs; these are not certified360languages. Related orthographic/variant files cannot count as independent language confirmations. Modern UDHR text also differs in genre/time from medieval Voynich; document-source recognition alone is not historical language identification.

## Independent verification and preservation


## Plain-language explanation

**Question.** Can the old multilingual files be prepared without looking ahead at the text reserved for later tests?

**Approach.** We assigned exact byte ranges before reading the translations, then read and checked only the reference portion. We kept two clearly named ways of dividing it into words and retained every original file.

**Findings.** All allowed text is valid UTF8. Eight files are too short to have a reference body under the declared rule, leaving380nonempty bodies. They may explain the later paper's eight exclusions, but we do not yet know that. We also found that the supposed metadata prefix actually contains translation text in inspected examples.

**Limits.** The split and counts are our documented preparation, not proven replicas of the2016study. Recognizing these modern translations would not establish what language Voynich represents. Reserved text remains closed.

**Next step.** Register a fixed known-source comparison using the recovered corpus, explicitly specifying whether the already-read prefix joins the reference text. Evaluate the original repeated-letter and symbol-frequency scores alongside a word-length comparison, retaining missing coverage, tied answers and tests where the correct base-ID group is absent. Keep the final portions and Voynich evaluation closed.

[Protocol](../experiments/E193_seedling_reference_protocol_v1.md), role manifest, complete summary, [validation](../results/E193/v1/validation.json), [header-only source report](E192_SEEDLING_ARCHIVE_HEADER_REPORT.md).
