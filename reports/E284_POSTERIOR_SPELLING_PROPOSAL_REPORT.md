_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E284: expansion-spelling proposals from unpaired historical training data

All three registered gates and independent arithmetic audit PASS. The unchanged training fits produce 52 fold/unit spelling proposals, 37 of which belong to the historical annotated fitting inventory. Ninety-six fold/unit entries abstain. These are substantially supervised, exposed historical controls, not Voynich sound values or 52 independent discoveries. [Protocol](../experiments/E284_posterior_spelling_proposal_protocol.md); [validation](../results/E284/v1/validation.json).


For every original candidate and abbreviation path in E283's unchanged training fit, count marked edges consuming each actual candidate substring. Weight by original-word posterior and occurrence count. This yields expected expansion counts across all alternatives, rather than assigning each observed word one guessed original. Summing the spelling counts by marker and length must recover E283's existing expected action counts.

Known source dictionary frequencies, language identity, mark surfaces and ordinary letter identities remain supplied. The method does not use occurrence canonical answers or annotation paths. It does not refit rates. One proposal per unit is the largest expected-count spelling, with lexical resolution of exact floating ties; abstain below .1 total expected actions for the unit. Every competing spelling/count is retained. All proposal files are written and hashed before the annotated expansion inventory is opened for assessment.

## Outcomes

| Fold | Proposed units | Proposal in annotated alternative set |
|---|---:|---:|
| 0 | 11 | 7 |
| 1 | 8 | 7 |
| 2 | 11 | 8 |
| 3 | 12 | 8 |
| 4 | 10 | 7 |

Across the five overlapping folds: 52 proposals over 12 distinct marker surfaces; 37/52 (71.15%) match at least one annotated fitting-page expansion, 15 do not. A match does not say that the spelling is intended in every occurrence or that it is the unit's only expansion. The 52 fold/unit entries are dependent because source vocabularies/training pages overlap. No independence test or language discovery claim follows.

All 400 training observations and 129,788 candidate bindings finish; spelling→marker/length conservation holds within 1e-8: PASS. Each fold proposes at least five units, with counts 11/8/11/12/10: PASS. At least half the proposals belong to annotated alternatives: PASS. The fixed procedure abstains on 96/148 fold/unit entries and preserves all alternatives. No top-count margin is below 1e-8 in this run; exact binary64 ranking remains documented rather than a claim of uncertainty-free rule selection.

## Verification and resources

Before historical extraction, 12 scientific fixtures and 9,654 source-free word/output checks match 15,522 exhaustive rational paths, including actual consumed spellings, literal/marked collisions, composite units, empty originals and explicit underflow errors. The later independent suffix/prefix implementation verifies all 129,788 historical candidate likelihood/spelling calculations, 269,573 observation-level spelling contributions, all five aggregate/conservation tables, proposal ranks and all 148 inventory assessments. It uses no producer expansion kernel. Retained counts are independently checked within the frozen numerical tolerance, then the exact declared ranking rule is verified on those retained binary64 counts.


## Interpretation and next model

Observation: posterior mixtures over a known dictionary can nominate some historically attested expansion strings without occurrence-level annotations. Inference: spelling-dependent availability is worth testing in this control. This is not a validated full mapping; proposals can be wrong, units can have multiple expansions, and low-evidence units abstain.

Next independently qualify a sparse spelling-rule channel with these proposals, a fixed small wildcard background and a matched background-only control. The denominator must include literal copying, every matching proposed rule and all permitted background actions. Rule/background collisions must retain both paths. The M-step must account for the remaining-length-dependent fixed background; the old literal-only normalizer is insufficient. Calculation sharing must retain per-position rule availability, not just shared prefixes. Then separately register historical recovery/density evaluation without selecting rules based on annotation matches.

## Plain-language explanation

**Question.** Can we suggest actual abbreviation meanings from written training words without giving the program each word's expanded answer?

**Approach.** I counted every possible letter stretch that each mark could replace, weighting all possible original words rather than choosing just one. I saved the proposals before checking the historical annotations.

**Findings.** The program proposed 52 fold-specific spellings; 37 were among known historical alternatives. It refused to propose a spelling for 96 entries with too little evidence. This is encouraging for the historical control.

**Limitations.** It still has a known language dictionary and ordinary letter values, advantages we lack for Voynich. The folds overlap, and a matching proposal does not mean every word using that mark has been read correctly.

**Next step.** Test whether these proposed meanings improve reconstruction of the historical words, using every proposal and keeping wrong ones and uncertainty visible.
