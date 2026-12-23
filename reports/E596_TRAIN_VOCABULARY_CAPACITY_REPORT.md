_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E596 — Fixed vocabulary capacity on separate training witnesses

14 October 2026. Registered before counting; outputs frozen before independent replay. All text derives from already training-only E030 records, strict-v1 spacing.

## Plain-language explanation

**Question.** Are our current small dictionaries large enough to explain all eligible training text with one fixed rule per word?

**Approach.** If a dictionary has 1,000 words and each word always produces one spelling, it cannot produce 2,000 different spellings. We counted distinct manuscript spellings in each transcription separately and compared them with the four fixed dictionary sizes. Repeated occurrences of the same word do not increase either count.

**Finding.** One transcription has 1,923 eligible spellings: more than the English sample dictionary's 1,112 words, but fewer than the other three dictionaries. The other transcription has 3,744 spellings: more than any of the four dictionaries. Five of eight witness/dictionary combinations therefore cannot cover all those exact spellings under the stated rule.

**Significance.** Small sample fits remain mathematically valid, but these dictionaries cannot support some whole-training-set models. This saves us from mistaking a successful six-word puzzle for an explanation of the book.

**Limits.** The two transcriptions have different usable coverage and reading conventions; their counts are not a comparison of languages or two measurements of an identical text sample. Real language vocabularies are much larger than our dictionary samples. Errors, word boundaries, multiple writers' rules, spelling variants and context-dependent encodings could also affect the assumption. This does not rule out English, Hebrew, Arabic or Latin.

**Next step.** Use the small dictionaries for explicit partial-coverage falsification tests, not a whole-book claim. Require independent corpus/domain evidence before changing the dictionary. Add fixed training constraints to candidate rules and check whether those rules can be decoded unambiguously.

## Exact scope and counts

The tested hypothesis is a single deterministic function from **one fixed finite vocabulary** to literal surface word strings, covering every selected eligible token of **one witness**. It includes any fixed composition of plaintext-unit encoding, formal-symbol rendering and whole-unit direction. It does not permit multiple outputs for a plaintext word. Necessarily |observed distinct types| ≤ |dictionary distinct words|. Passing that inequality supplies no actual encoder and says nothing about syntax or meaning.

| Witness, strict spacing | Eligible loci | Folio groups | Tokens | Distinct spellings |
|---|---:|---:|---:|---:|
| ZL | 682 | 43 | 5,682 | 1,923 |
| IT | 1,575 | 45 | 14,251 | 3,744 |

| Fixed vocabulary | Dictionary words | ZL capacity result | IT capacity result |
|---|---:|---|---|
| AR_LETTERS | 3,211 | Not excluded by cardinality | Excluded; deficit 533 |
| EN_LETTERS | 1,112 | Excluded; deficit 811 | Excluded; deficit 2,632 |
| HE_FINAL | 2,938 | Not excluded by cardinality | Excluded; deficit 806 |
| LA_EXPANDED | 2,554 | Not excluded by cardinality | Excluded; deficit 1,190 |

No merge, normalization, frequency threshold, added source route, protected text or dictionary expansion. All literal types and 19,933 token references are retained, with training group/page/locus/index provenance. More IT eligible types cannot be interpreted as a linguistic property because cohorts and transcription/eligibility differ. Formal segmentation ambiguity does not evade the inequality under a fixed deterministic encoder plus renderer: a fixed input still has one rendered output.

## Qualification, audit and failure retention

Five tests pass, including exhaustive small functions with 0–3 input types and 1–4 possible outputs and all target subsets. They check the necessary capacity condition, duplicate occurrence handling, literal Unicode distinction and refusal to call an admitted count an actual fit. The independent audit imports no capacity helper, reconstructs both memberships, replays every token reference and exactly reproduces all eight cells. P1–P5 pass. This is a counting certificate; it does not need a cipher search or an assumption of injectivity/unique decodability.


Artifacts: [protocol](../experiments/E596_TRAIN_FUNCTIONAL_VOCABULARY_CAPACITY_PROTOCOL.md), matrix, literal types, token references, independent audit. E595 positives and all prior failures/censors are unchanged.

## Research implication

The next candidate-word checks must be labeled partial training tests. A broader independently selected lexicon, context-dependent output, multiple keys or another word-formation model is a different hypothesis requiring a new registration. Do not add selected words just to rescue an appealing reading. No underlying language, sound value, cipher family or translation is established.
