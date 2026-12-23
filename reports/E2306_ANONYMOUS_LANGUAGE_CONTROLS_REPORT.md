# Two known languages could not be identified from within-line word repetitions

## Plain-language account

Before using repeated-word positions to name a Voynich language, we asked the test to recognize works with known answers. It learned its acceptance limits from Arabic and Latin versions of Genesis and Exodus, holding out an entire named book at a time in both languages. Its external challenges were twelve Arabic medical samples, twelve Latin scholastic samples, and seven Gothic samples that it should refuse. All were put into the same 501 line lengths. Every line could use its own private word dictionary.

**Neither version uniquely identified a single external sample correctly.** With word positions retained, all 24 Arabic and Latin samples fell inside both acceptance regions. All seven Gothic samples fell inside at least one. With word order erased, all twelve Latin samples still fell inside both; five Arabic samples were ambiguous and seven were uniquely assigned the wrong language. Six of seven Gothic samples fell inside at least one region.

| Representation | Correct nearest language, Arabic / Latin external samples | Uniquely correct, Arabic / Latin | Gothic inside at least one region | Best possible correct admissions at zero false eligibility for a single-language distance threshold |
|---|---:|---:|---:|---:|
| Repeated-word positions | 3/12, 5/12 | 0/12, 0/12 | 7/7 | 0/12 for each language |
| Repeat counts alone | 4/12, 1/12 | 0/12, 0/12 | 6/7 | 0/12 for each language |

Even with hindsight, the smallest distance of a wrong-language external sample to each candidate was no larger than the smallest distance of a correct-language sample. A stricter cutoff on that candidate's distance cannot accept an external positive here while keeping every external negative outside. This finite result applies to these distances and source works. It does not exclude tests with other evidence or joint decision rules.

The cross-book nearest-language baseline was also uneven. On ordered word patterns, Arabic Exodus and Latin Genesis were recognized in 3/3 and 5/5 samples; Arabic Genesis and Latin Exodus in 0/4 and 0/4. With multiplicities alone the corresponding counts were 3/3, 5/5, 1/4 and 0/4. Work, source edition and word division can matter even when all letter identities disappear. Only the manuscript line lengths were used. No manuscript language score was calculated.

This route is parked. Next study a question that two actual transcriptions can answer. After learning a conversion between recording systems on other leaves, can their **unspaced** character strings locate a word boundary in every optimal alignment, even where the editors disagree about the number of words on a line? Compare with word-width and spacing controls before using a boundary as evidence.

[Protocol](../experiments/E2306_ANONYMOUS_LANGUAGE_CONTROLS.md), freeze `85bb68e8afcf267e7bb3231504b25e806c41a2bf`. The corpus- and sample-level results agreed in the independent audit, SHA256 `7625e91146a3e14897b465530dee5124e8d1007543e7fbfb9c8015bee3bf6747`. All 16 new reads closed; no excluded books or protected text used.
