# E063 - Known-key dictionary coverage and ambiguity

## Plain-language explanation

We tested an easier version of decoding: suppose we already know which letter is which, but letters within each word have been scrambled. We used a dictionary built from 10,000 words of known text, then checked 12,000 other word occurrences in each of eight spelling views. A dictionary candidate had to contain exactly the same letters as the target.

A match is not always the answer. For example, a dictionary containing "stop" can match the letters in an unseen "pots" without containing the right word. We kept every candidate and counted missing, unambiguous and ambiguous answers separately.

The clearest caution comes from Hebrew final-letter folding: ignoring special final forms increased the apparent match rate from 65.72% to 67.34%, while the actual recoverable-word ceiling stayed at 60.74%. Unique correct matches fell from 40.36% to 33.26%. The extra matches therefore did not make this sample more recoverable with this dictionary. This is a result about these modern-text controls and this fixed dictionary, not evidence against Hebrew as the manuscript language.

The next question is whether neighboring words help choose correctly when several dictionary candidates exist. Even a perfect choice cannot recover a word absent from the dictionary under this strict setup. We still have no Voynich letter key or translation.

## Frozen question and scope

The [protocol](../experiments/E063_known_key_lexicon_protocol_v1.md) and [preregistration](../data/metadata/E063_preregistration.json) precede outcomes. Inputs are the preserved E055 fit/query selection and E057 second query batch. All eight views use 10,000 GEN/EXO fitting tokens and 24 query blocks of 500 normalized tokens: 12 from each batch, four each from LEV/NUM/DEU. These related translations and adaptive batches are not independent replications. No native manuscript text or main holdout was opened.

Bag equality is exact Unicode multiplicity after the previously frozen view normalization. Targets are the same-view normalized strings. Artificial-abjad recovery does not restore deleted vowels. The fit-only lexicon retains every candidate and its fitting frequency; no most-frequent winner is selected.

## Results

All percentages below use 12,000 query occurrences per view. Bag-hit rate counts any candidate; oracle ceiling counts the true target among candidates. The ceiling is an upper bound for a strict fixed-lexicon decoder, not achieved decoding accuracy.

| View | Fit word types | Any match | True target / ceiling | Unique correct | Ambiguous with target | Wrong-only match |
|---|---:|---:|---:|---:|---:|---:|
| AR_LETTERS | 3211 | 57.99% | 55.76% | 49.82% | 5.94% | 2.23% |
| EN_ABJAD | 964 | 89.25% | 87.72% | 56.88% | 30.83% | 1.53% |
| EN_LETTERS | 1112 | 86.10% | 85.51% | 78.70% | 6.81% | 0.59% |
| HE_FINAL | 2938 | 65.72% | 60.74% | 40.36% | 20.38% | 4.97% |
| HE_FOLDED | 2938 | 67.34% | 60.74% | 33.26% | 27.48% | 6.60% |
| LA_ABJAD | 1918 | 81.56% | 74.08% | 45.58% | 28.51% | 7.47% |
| LA_EXPANDED | 2554 | 65.00% | 63.97% | 53.30% | 10.67% | 1.03% |
| LA_LITERAL | 2554 | 64.90% | 63.97% | 53.31% | 10.66% | 0.93% |

Five exhaustive categories are preserved in the 264 summary rows at block, book/batch, batch and pooled-view levels. The occurrence ledger contains all 96,000 targets, original IDs, exact bags and complete candidates/counts. The lexicon ledger records 16,767 view-specific bag groups. Type and bag inventories are separate from token accuracy. Equal-block and pooled rates agree exactly because all query blocks have 500 tokens.

Hebrew HE_FINAL has 486 unique-wrong and 111 ambiguous-without-target hits (597 total). HE_FOLDED has 628 and 164 (792 total). Both contain 7,289 recoverable targets, although unique correct occurrences decrease from 4,843 to 3,991 and ambiguous target-present occurrences increase from 2,446 to 3,298. Latin abjad wrong-only matches are 897/12,000 = 7.475%; this gap is large enough to matter when interpreting headline dictionary-hit percentages.

## Interpretation and limits

Observation: every bag-hit count equals recoverable targets plus wrong-only hits, and all fixed-lexicon oracle ceilings equal exact fitting-vocabulary coverage. Inference: dictionary-hit rates can exaggerate word recovery even with the correct key already supplied. This is a necessary-condition audit, not a language classifier or decoder.

The fitting dictionary is deliberately limited to the existing 10,000-token controls; it is not the original Hauer-Kondrak training corpus or a comprehensive dictionary. Richer vocabularies may improve coverage while adding ambiguity. Differences between languages reflect these sources, morphology, segmentation and normalization together; they do not rank decipherability in general. View selections can shift after empty-output deletion, so cross-view changes are not presented as paired causal effects. Hebrew final-form equality of target coverage is an observed finite-sample result, not a universal property of folding.

No language, cipher family, juniper reading or glyph identity is established. Earlier exact-sorting and shared-threshold results retain their narrower scopes.

## Verification and preservation

Fourteen scientific fixtures passed. An independent verifier used sorted-character bags and direct fit-word counts rather than the production bag/category functions. It reconstructed 80,000 fitting entries, 16,767 lexicon groups, all 96,000 occurrence records and 264 summaries, including role/ID separation and exact algebraic identities. All 2,243 prior unique hashes remain intact. The CPU run took 6.90 seconds and wrote about 2.12 MB before validation files; no GPU/Azure. [Validation](../results/E063/v1/validation.json).

An early tool response arrived before the output was collected, briefly making completion unclear; the completion record and process check resolved this. Duplicate launch attempts were refused by the existing-output guard. No partial output was replaced, no analysis rule changed and no scientific rerun was required.

## Next step

Register a fixed-vocabulary known-key context decoder, comparing unigram frequency with a smoothed bigram model on the same frozen controls. Preserve unknown words and use the E063 ceiling to distinguish vocabulary limits from candidate-selection errors. [E064 design](../experiments/E064_design_brief.md).
