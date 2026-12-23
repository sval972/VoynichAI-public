# E480 — Correct anchors can leave ambiguity while a wrong anchor creates false precision

Five complete correct-crib systems were eligible; seven censored systems were explicitly excluded from complete-set refinement. Four eligible systems already had one correct key and made no new query. The sole ambiguous system, Sanskrit BASE_MARK, began with56keys and81covered continuation-word queries.

Four correct additional anchors reduced the key set56→12→6→4→2. The true key remains. The procedure stopped because none of the81covered eligible queries distinguished the final pair, not because it exhausted the eight-anchor cap. This is ambiguity under that declared query pool, not a universal impossibility of resolving the key.

A deliberately wrong first answer instead reduced56→6→3→2→1, leaving a unique wrong key. Under the preregistered coherent-false-oracle rule, subsequent answers came from the first retained false key. In this concrete example those three later answers happened to equal the actual words. They were not independently obtained clues, and this conditional result is not a natural false-decipherment rate.

| Source word index | Correct-answer retained keys | False-first retained keys |
|---:|---:|---:|
| 485 | 12 | 6 |
| 32 | 6 | 3 |
| 53 | 4 | 2 |
| 399 | 2 | 1 |


The first chosen word index485has actual literal reading “गमनागमनस्य”; the wrong answer is “गमपनागमपनस्य”. Subsequent selected indices32,53,399have identical oracle/actual strings in both arms. The query selector did not consult those answers before choosing: it minimized the largest candidate partition, then maximized the number of different predictions, then used source index for ties. Every full partition and retained-key index is preserved.

This supports the practical value of independently verified word anchors while showing their limits. Several correct full words can leave unit-expansion ambiguity, and a mistaken first identification can yield a more precise but false answer. A unique key conditional on supplied words does not independently certify those words, physical units or meanings. These known-text controls do not refute a particular manuscript plant/month hypothesis or demonstrate a native language.

Ten fixtures passed. Independent audit reconstructed all eligibility, selection rules and literal partitions, checking8refinement steps and11,845candidate/query predictions. The same immutable candidate sets and reference TRAIN words are reused; this is internal computational validation, not a blind oracle or fresh corpus evaluation. No new key search or favored-key fitting occurred.

Outputs were bound before audit. Producer body0.27seconds; guarded production/audit3.00/3.05seconds, no physical storage events. No native/protected text, image views, language claims, model training, GPU, network or Azure resources.

Next inspect why the final two correct-answer keys cannot be separated within the fixed covered-query pool, then seek independent physical/semantic anchors. Any broader query scope must be separately registered and cannot retroactively make the original result unique.

## Plain-language explanation

**Question.** Do extra known words make an ambiguous decoding reliable?

**Approach.** We selected informative words using the competing keys' predictions, then supplied either correct answers or one deliberately wrong first answer.

**Findings.** Correct clues left two possible keys. The wrong first clue led to one wrong key, even though the later supplied answers happened to match the real words.

**Limitations.** This is a constructed known-text control. The later false-oracle answers were generated coherently, not independently identified from pictures. It cannot say that a manuscript clue is wrong.

**Next step.** Require independent support for a clue and new predictions; do not let a unique fit certify its own starting guesses.

[Protocol](../experiments/E480_COMPLETE_KEY_ANCHOR_REFINEMENT_PROTOCOL.md), complete records, independent audit.
