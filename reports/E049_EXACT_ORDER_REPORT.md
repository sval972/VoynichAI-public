# E049 - Exact global word-order feasibility

## Plain-language explanation

We tested one very specific interpretation of the anagram clue: perhaps the manuscript's symbols were put into the same alphabetical order inside every word, and then renamed. That rule makes a clear prediction. A word like ABBA cannot be sorted in any alphabet, because A would need to come both before and after B. Changing the reading direction does not fix it.

Both transcriptions fail this exact rule, whether we count individual EVA characters or the project's existing canonical units. About 14-19% of the words already contradict the rule on their own. Even after putting those words aside, different remaining words disagree about which unit must come first. So the failure is not confined to one unusual word or one transcription convention.

This does not mean Hebrew has been ruled out. It also does not reject arbitrary scrambling within words, which is more flexible than sorting. The published Hebrew proposal already reported imperfect ordering in a different transcription. Our result supplies checked, local counterexamples and a minimum number of words requiring an exception under this narrow rule. Next we can bound how many further exceptions are forced by disagreements between different words, without inventing a translation or choosing a favorable alphabet.

## Frozen question and data

[Protocol](../experiments/E049_exact_order_protocol_v1.md), [preregistration](../data/metadata/E049_preregistration.json), exposure record. The fixed model is a bijective substitution plus one exact global nondecreasing within-word ordering. Word boundaries and units are supplied; homophony, transcription repair and noise are not part of this model.

All tokens in the established strict E030 matched training cohort enter, including first and one-unit words. Each witness has679 loci in43 physical groups. ZL and IT are separate correlated readings, not independent replications. EVA_CODEPOINT and STA_CANONICAL are fixed representations, not proposed historical alphabets. No main validation/test computation.

## Results

| Witness | Representation | Words | Literal types | Unit labels | Individually impossible words | Fraction | Impossible types |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL | EVA codepoints | 5,647 | 1,918 | 23 | 1,052 | 18.63% | 657 |
| IT | EVA codepoints | 5,702 | 1,878 | 20 | 1,049 | 18.40% | 640 |
| ZL | Canonical STA | 5,647 | 1,918 | 37 | 822 | 14.56% | 555 |
| IT | Canonical STA | 5,702 | 1,878 | 37 | 814 | 14.28% | 535 |

An impossible word has a unit appearing in two separated runs. Each saved occurrence includes its lexicographically first ABA position triple. Contiguous repetition is permitted. These counts are lower bounds on whole tokens requiring some change under the exact model, not estimated transcription-error rates or minimum numbers of character edits.

All four primary graphs contain directed cycles. More strongly, all four registered diagnostic graphs remain cyclic after excluding every individually impossible word. Their strict-edge counts are respectively170,166,280,290 for ZL-EVA,IT-EVA,ZL-STA,IT-STA. The full graphs have182,176,303,306 edges. In each configuration the contradiction belongs to one large strongly connected component; isolated labels remain preserved.

Deterministic diagnostic examples (zero-based token index, selected by the frozen graph rule):

| Witness / panel | Requires one direction | Requires the opposite |
|---|---|---|
| ZL EVA | akeom, f111r.34 index6: a before k | okar, f100v.21 index6: k before a |
| IT EVA | akchedy, f111v.48 index8: a before k | okar, f100v.21 index6: k before a |
| Both STA | choy, f100v.21 index3: A1 before A2 | yotaiin, f102v2.39 index0: A2 before A1 |

STA A1/A2 are mapping identifiers; these examples do not assign sounds. They are source-transcription certificates, not newly adjudicated handwriting. Choosing different alphabet names cannot remove a graph cycle. Reversing every word reverses edges and also preserves cycles.

## Verification and operational record

22 scientific tests pass, including exhaustive sorting/permutation comparisons for all short three-symbol words and all two-word combinations through length3, bijective renaming, reversal, contiguous repeats, multi-character unit IDs and fail-closed split checks. A separate verifier reconstructed22,698 occurrence rows,1,873 edge records with every supporting occurrence,172 physical-group summaries and242,946 transitive-closure updates. It checked shortest cycle lengths with a separate graph algorithm. All1,551 prior hashes remain intact. [Validation](../results/E049/v1/validation.json); full results.

The native run took3.68 seconds and saved approximately1.26MB before the final report seal. A pre-run Windows directory-creation attempt reported WinError483. The drive subsequently reported Healthy/OK with about91GB free, prior checksums passed, and one bounded retry succeeded. No native outcomes existed at the failed attempt; the error record and both run logs remain preserved. No GPU, Azure or long-running job.

## Interpretation and next step

**Observation:** repeated separated units and across-word order conflicts occur in both fixed representations and readings. **Inference:** exact global sorting with a bijection is impossible for these observed cohorts. **Unresolved hypotheses:** arbitrary anagrams, noisy/partial ordering, other unit systems, Hebrew or another language, and the botanical clue.

The original Hauer-Kondrak result used35 Currier symbols and different pages; this is not a replication or a novel refutation of their paper. Their order-invariant decomposition discards precisely the within-word ordering tested here. No language probability, p-value or decipherment percentage follows from this study. The next [E050 design](../experiments/E050_design_brief.md) will quantify a conservative whole-token exception lower bound from disjoint contradictions, with no fitted alphabet or post-hoc error allowance.
