# E064 - Known-key contextual decoding

## Plain-language explanation

We gave the decoder the correct letter key and asked it to choose among words with exactly the same letters. One version picked the most frequent dictionary word. The other also considered which words tend to occur next to one another in the fitting text. Both had the same limited dictionary. Missing words remained failures.

Context helped in all eight spelling views, but only modestly overall. In Hebrew with final forms retained, it corrected 127 frequency-only mistakes while introducing 28 new mistakes: a net gain of 99 out of 12,000 words. Its total was 6,749 correct words, below the dictionary limit of 7,289. The much larger remaining problem was the 4,711 target words absent from the dictionary.

This shows the small decoder uses some real context in known texts. It does not supply a Voynich letter key or show that the manuscript contains these languages. Our next test asks whether dictionary scores themselves prefer the correct key over slightly wrong keys.

## Method

The [protocol](../experiments/E064_known_key_context_protocol_v1.md) fixes all parameters before outputs. Fit-only unigram counts use half-count smoothing over fit vocabulary plus an unknown symbol. Bigram probabilities add 20 times the unigram distribution to observed outgoing counts. Exact rational dynamic programming chooses the highest-probability candidate path; all optimal-path ties are counted, with a deterministic reverse-lexicographic tie choice. No floating tolerances, beam pruning, hyperparameter fitting, target insertion, spelling edits or vowel restoration.

Training transitions reset at book/verse and fitting-block boundaries. Query decoding resets at verse and 500-token block boundaries; there is no end-of-sequence score. Missing bags permit only the unknown symbol. Nonempty bags permit all and only their E063 candidates. Query targets enter accuracy scoring after inference. All eight views and both previously exposed batches remain separate; these are related modern-text controls, not independent validation or manuscript holdouts.

## Results

All rows have 12,000 query occurrences. Oracle ceiling means target is in the fixed lexicon; it is not attained decoder accuracy.

| View | Frequency correct | Context correct | Ceiling | Gains | Regressions | Context accuracy |
|---|---:|---:|---:|---:|---:|---:|
| AR_LETTERS | 6522 | 6541 | 6691 | 30 | 11 | 54.51% |
| EN_ABJAD | 10181 | 10211 | 10526 | 175 | 145 | 85.09% |
| EN_LETTERS | 10196 | 10206 | 10261 | 31 | 21 | 85.05% |
| HE_FINAL | 6650 | 6749 | 7289 | 127 | 28 | 56.24% |
| HE_FOLDED | 6432 | 6573 | 7289 | 181 | 40 | 54.77% |
| LA_ABJAD | 8062 | 8108 | 8890 | 152 | 106 | 67.57% |
| LA_EXPANDED | 7571 | 7586 | 7676 | 35 | 20 | 63.22% |
| LA_LITERAL | 7572 | 7587 | 7676 | 35 | 20 | 63.23% |

Context gains range from 10 to141 words per12,000 (0.08 to1.18 percentage points). All changes occur within ambiguous bags; unique candidates and no-candidate outputs remain fixed. Context sometimes breaks a correct frequency preference: for English artificial abjad,175 gains are partly offset by145 regressions. Report every view rather than selecting a favorable variant.

There are540 segments with more than one exact optimum out of5,898 query segments. Reported correctness includes the preregistered deterministic tie choice; tied solutions are not unique decipherments. The segment ledger preserves candidates, complete paths, exact rational scores and optimal-path counts. The prediction ledger preserves all96,000 occurrence outcomes. Summaries include264 block/book/batch/view rows and all five E063 error categories.

## Interpretation and limits

Observation: adding this fixed adjacent-word model improves pooled-view recovery modestly; gains and regressions both occur. Inference: some candidate ambiguity is resolvable from the frozen fit text. This does not show long-range semantics, grammatical translation, optimal smoothing, or general superiority across languages. No formal significance claim is made from dependent source translations or adaptive query reuse.

The correct key was supplied. Vocabulary was limited to10,000 fitting tokens/view, and normalized-word targets exclude any obligation to recover deleted vowels. The model cannot emit absent words except a single unknown symbol, which never receives recovery credit. The denominator stays12,000 perview. Do not confuse compatibility, maximum path probability, oracle coverage and exact word recovery.

## Verification

Fourteen scientific tests passed, including exhaustive tiny-path optima, exact ties, unknown output, probability normalization and boundary resets. Independent code reconstructed fit sufficient statistics, used full-path rational dynamic programming to check146,556 probability products across5,898 segments, verified all96,000 predictions and264 summaries, and checked all2,266 prior unique hashes. [Validation](../results/E064/v1/validation.json). The production run took9.09seconds and wrote7.07MB before validation. No native data, GPU or Azure. An initial file-creation attempt failed because the new models directory did not yet exist; it was created before tests or corpus execution. No scientific output was changed.

## Next step

[E065 design](../experiments/E065_design_brief.md): exhaustively perturb the correct key by one pairwise letter swap within each fitting alphabet. Test whether dictionary-hit optimization favors any such wrong key, separating score ties caused by unchanged observed bags from ties with changed bags. This is a local key-objective audit, not a full substitution search.
