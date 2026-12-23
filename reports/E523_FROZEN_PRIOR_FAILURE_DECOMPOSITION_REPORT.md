# E523 — Both changed words and their neighbors drive the wrong winner

This is an exploratory explanation of the already observed E522 failure. No model, candidate, source representation, parameter, scoring mask or ranking changed. All 175,644 word-slot allocations across 82 identities and three context orders reconcile with the frozen scores; 2,870 differing slot rows are retained. Six fixtures pass, and the independent event-ownership and suffix-arithmetic audit reproduces allocations and support counts. Both guards are clean.

The five-character total-score winner INFERRED_64 changes six of the 714 scored source word positions and adds seven character events relative to the actual key. Its full key codepoint cost is 421, versus 415 for the actual key. Its advantage of 3.7186 log units divides into 1.8036 from changed word slots and 1.9150 from six unchanged following-word slots. A slot includes its word plus the following space, or the sentence END. Changes influence later context, so identical next words can receive different probabilities.

| Original TRAIN word index | Actual legacy-view word | Wrong candidate word | Actual minus candidate log contribution |
|---|---|---|---:|
| 114 | संघेन | संघटनेन | +5.1896 |
| 295 | दण्डं | दण्ड | -1.8002 |
| 353 | न्यायपीठै | न्यायपीठेन | -3.8387 |
| 442 | काले | कारणात् | -4.9548 |
| 444 | दण्ड | दण्डं | +1.8002 |
| 447 | दण्ड | दण्डं | +1.8002 |

These are literal token comparisons, not certifications of grammatical Sanskrit. The older source's punctuation and spelling uncertainty can matter; the model was trained on a different corpus. The contribution allocation is an accounting convention, not a causal explanation or semantic label. The unchanged neighboring terms include both gains and losses, all preserved in the detailed output.

There are zero wrong candidates with the same total predicted-event count as the actual key in this fixed 82-identity pool. Therefore this test cannot establish successful selection among equal-length alternatives. A shorter-only rule already places truth first; longer context overturns that answer. No preferred score view, penalty or hyperparameter was tuned to restore the right key.

Next use a separately frozen control where literal character swaps preserve all lengths, with the evaluated source group excluded from its prior training. This tests a narrower question: whether a small prior can distinguish equal-length character mappings beyond character frequencies. Existing exposed TRAIN roles remain unchanged; such an internal control is not fresh manuscript validation, and swaps may make dictionary-invalid words, unlike E522's stronger confusers.

## Plain-language explanation

**Question.** Why did the model prefer the wrong reading?

**Approach.** We kept the model fixed and broke its score into contributions at the original word positions, including effects on the next word.

**Findings.** The wrong winner changes only six scored words. About half of its advantage comes from those changed words and half from how their endings affect the following words' scores. Every wrong candidate is longer than the actual reading, so the earlier test also had a length shortcut.

**Limitations.** Familiar-looking word endings are not proof of the right meaning. The older source also has spelling and punctuation uncertainty. Explaining a failed score does not fix the decoding.

**Next step.** Run a control with equal-length alternatives and a separate training source group, keeping this failure intact.
