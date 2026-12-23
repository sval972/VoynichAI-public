**Reproduction note.** Run `python replicate.py` from the repository root to verify the six strict native rows for m, r and n and the sample sizes. The other tables are outside this check. Code and inputs

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E030: word endings and line endings are different signals


## Plain-language explanation

Your observation led to a measurable result. Some symbols strongly prefer the ends of the apparent words. But “end” is not one thing: the symbol labeled **m** is also especially common at the end of a line, whereas the symbol labeled **n** strongly favors word endings without the same line-ending concentration.

In the strict samples, about **96–99% of m occurrences are word-final**, and about **70% of those word-final occurrences are also at line ends**. The symbol labeled **r** behaves differently: about 77% of its occurrences are word-final, but only about 6–8% of those are at line ends. These Latin letters are transcription labels, not sounds we have decoded.

That makes the proposed r/m relationship worth a closer test. A writer might change a letter's shape near a line ending, but different words, endings, abbreviations, or layout conventions could produce similar counts. We have not shown that r and m are the same letter. We also found exceptions, so the statement “these symbols occur only at endings” is too strong for these samples.

The reassuring part is that the contrast survives comparing exactly the same passages in two transcriptions. The next step is to check whether comparable word forms occur with both endings in enough different positions and folios. We should establish that support before fitting a model or assigning any sound. Nothing in this result identifies Hebrew or confirms the juniper reading.

## Scope and exclusions

We retained the existing ZL/IT transcription views and three spacing policies, together with their exact E008 EVA-to-STA conversions. EVA counts codepoints; detailed STA counts complete documented units, including multi-codepoint spellings. No alphabet is declared historically correct.

| View | Eligible loci | Physical folios | Tokens |
| --- | ---: | ---: | ---: |
| ZL strict-v1 | 682 | 43 | 5,682 |
| IT strict-v1 | 1,575 | 45 | 14,251 |
| ZL uncertain-split-v1 | 1,216 | 45 | 11,044 |
| ZL uncertain-join-v1 | 1,211 | 45 | 10,237 |

IT's three spacing policies produce identical native samples here; they are redundant checks, not three replications. The registered comparison family has **32 configurations**: native views, same-policy witness intersections, and within-witness split/join intersections, each in EVA and STA. Counts across them overlap and must not be added as independent evidence.

Eligibility is deliberately conservative: complete supported prose loci with at least three tokens. Single-/two-token lines, many uncertain readings, linked fragments, drawing interruptions and other flagged material remain excluded. ZL has 2,817 training loci assessed per policy; IT has 2,647. Exclusion categories overlap. The retained loci are transcription-supported line proxies, not newly verified physical images. A missing paragraph-end mark is recorded as **unmarked/unknown**, never inferred to mean a genuine paragraph interior. Single-unit tokens are retained separately; single-token lines are outside this sample.

The eligibility ledger preserves every inclusion/exclusion decision. Source sequences and spans retain all nonfinal cases; the r/m occurrence ledger supplies their exact coordinates. No exceptions were silently removed.

## Word-final preference versus line-final concentration

“Token-final” includes single-unit tokens; the complete cells distinguish them. “Line-final” below means the last token of an eligible locus. Denominators differ: the first proportion asks where a symbol occurs inside words; the second asks where its **word-final uses** occur on the line.

| Witness, strict sample | Symbol | Token-final / total | Token-final share | Line-final / token-final | Line-final share |
| --- | --- | ---: | ---: | ---: | ---: |
| ZL, native | m | 145/146 | 99.32% | 101/145 | 69.66% |
| ZL, native | r | 781/1,016 | 76.87% | 59/781 | 7.55% |
| ZL, native | n | 982/991 | 99.09% | 96/982 | 9.78% |
| IT, native | m | 376/391 | 96.16% | 267/376 | 71.01% |
| IT, native | r | 2,083/2,708 | 76.92% | 125/2,083 | 6.00% |
| IT, native | n | 2,377/2,393 | 99.33% | 220/2,377 | 9.26% |
| ZL, witness matched | m | 144/145 | 99.31% | 100/144 | 69.44% |
| ZL, witness matched | r | 773/1,008 | 76.69% | 58/773 | 7.50% |
| ZL, witness matched | n | 972/980 | 99.18% | 96/972 | 9.88% |
| IT, witness matched | m | 150/151 | 99.34% | 106/150 | 70.67% |
| IT, witness matched | r | 763/1,000 | 76.30% | 56/763 | 7.34% |
| IT, witness matched | n | 980/984 | 99.59% | 98/980 | 10.00% |

The strict witness-matched sample contains **679 shared loci**. Its token counts differ slightly (ZL 5,647; IT 5,702) because transcriptions differ; locus matching does not force identical token segmentation. In this matched sample, m is token-final in **144/145** ZL and **150/151** IT occurrences. The larger native-sample discrepancy, 99.32% versus 96.16%, should therefore not be interpreted solely as witness disagreement: the native eligible samples differ substantially.

In the native strict samples, only 12.00% of ZL tokens and 11.05% of IT tokens occupy a line-final slot. Relative to those opportunities, word-final m uses are concentrated at line ends by factors **5.80** and **6.43**. Word-final r has factors **0.63** and **0.54**. These ratios describe distribution; they are not estimates of a causal writing rule or significance tests.

The alphabet-wide inventory also distinguishes n: it is about 99% token-final, yet only about 9–10% of its final uses occur at line ends. This descriptive comparison was chosen from the complete inventory after seeing results; it is not a separately confirmed discovery. All other units remain in the saved tables.


The figure uses the same 679 strict loci for both witnesses. The right panel conditions on token-final r or m: m accounts for about **6.4–6.5%** of that pair in interior tokens, versus **63.3–65.4%** in last tokens. This is a within-pair descriptive balance, distinct from the 70% line-concentration statistic above. It does not condition on identical stems, word length, lexical content or hand, so it does not identify allography.

## Paragraph markers and singletons

The r/m contrast is not confined to loci explicitly marked as paragraph endings. Within the strict matched **unmarked/unknown** stratum, m's share among final r/m events is 6.58% ZL / 6.17% IT for interior tokens, versus 67.94% / 71.43% for last tokens. On explicitly marked paragraph-end loci, the corresponding values are 5.77% / 7.83% versus 40.74% / 37.93%; counts are smaller there. Marker absence remains unknown, so these are annotation strata rather than proof that paragraph position is controlled.

No singleton m token occurs in ZL strict native; IT strict native contains three, all last tokens in the unmarked/unknown stratum. Their separate cells prevent double counting as both initial and final. No claim about excluded single-token lines follows.

## Spacing and representation sensitivity

The ZL split/join comparison holds **1,211 loci fixed**. Splitting uncertain gaps gives 11,027 tokens; joining gives 10,237. The underlying EVA character counts for these three symbols stay fixed, while boundary status changes:

| Symbol | Same-locus split: final / total | Same-locus join: final / total | Nonfinal exceptions: split → join |
| --- | ---: | ---: | ---: |
| m | 270/275 (98.18%) | 267/275 (97.09%) | 5 → 8 |
| r | 1584/2010 (78.81%) | 1421/2010 (70.70%) | 426 → 589 |
| n | 1829/1848 (98.97%) | 1790/1848 (96.86%) | 19 → 58 |

The line-ending m signal survives both policies. Other details move materially, especially r's word-final fraction and n's exception count. This is a direct reminder that apparent spaces influence the proposed rule.

Detailed STA preserves standalone m as B3. It partitions EVA's n-ending family into codes including E2=n, F1=in, G1=iin and H1=iiin. Thus a long list of end-heavy STA units is not independent evidence for many different final letters. Under ZL split spacing, H1 has 51 occurrences and no nonfinal case in the native/spacing-matched samples, but under join spacing it has two nonfinal cases. Its native strict sample is below the reporting floor. This is a bounded zero-exception cell, not a universal prohibition.

**No EVA unit meeting the registered support floor has zero nonfinal occurrences in any of the 16 EVA configurations.** The floor is 50 occurrences, 10 distinct surface types and five physical folios. It is a descriptive screening convention, not a power analysis. Rare zero-exception units remain visible and labeled insufficient support. In the complete STA family, supported zero-nonfinal classifications occur only for H1 in three overlapping ZL split-spacing configurations; those are not independent replications.

## What changes in the research strategy

H009 now has supported **distributional prerequisites** in this selected training material: ending preference is real, and the preselected r/m candidate has a strong line-position contrast that survives matched-witness and spacing checks. **Allograph identity remains untested.** The result fits neither a proof of a Hebrew final-letter system nor a rejection of Hebrew under an unspecified cipher.

Before fitting, [E031's prospective design](../experiments/E031_design_brief.md) will ask whether final-r/final-m forms share enough exact remaining text and comparable positions/folios to separate composition effects from variant choice. This is a conditional text-pattern comparison, not an assertion that the remainder is a linguistic stem. If support is poor, preserve that limitation rather than expanding mappings or weakening gates. A later predictor must score original surface strings with normalized probabilities and compare equally flexible alternatives.

H010 botanical and H011 language hypotheses receive no new direct evidence. No plants were identified, sounds assigned, or translations generated. E029 remains a preserved deferred generator question. The previously reused training folds are still development material; no final confirmation set has been spent. Novelty is unestablished, particularly because the r/m lead came from existing literature reviewed in LR001.

## Verification, artifacts and reproduction

The run completed in **13.67 seconds**; independent verification took **9.95 seconds**. All **17 relevant scientific tests** pass. Separate counting logic reconstructs all **1,200 unit rows**, **38,400 complete role cells**, cohort membership, source/spacing eligibility, type/folio support, denominator identities and the **15,032** saved r/m occurrences across overlapping native views. The verifier counted 1,612,770 position events across overlapping configurations; this is an audit-work count, not the size of an independent corpus. Earlier seals and source hashes pass.

There was no numerical failure or protocol deviation. Core run artifacts occupy about 3.23 MB before validation and figure. No GPU, cloud, new package, long-running job, native-source correction or external publication was needed. The figure was visually inspected.

- Full results and provenance
- Complete role cells, folio counts, cohort memberships
- [Independent validation](../results/E030/v1/validation.json), test log

For a fresh run, use `python tools/run_positional_inventory.py --output results/E030/reproduction-1`; existing output directories are refused. `python tools/verify_positional_inventory.py` audits canonical v1 and preserves its first validation/test files on repeats. No old experiment verifier was rerun. The original E030 design/protocol, E001–E028 and LR001 artifacts remain unchanged.
