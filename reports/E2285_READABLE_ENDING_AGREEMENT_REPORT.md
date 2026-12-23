# Neighboring endings recover inflected Latin forms on held passages

## Plain-language account

Take two words with the same written stem but different endings. Hide which ending occurred after each of two different preceding words. The reader sees only the last character of each preceding word. It learns associations from other sentence blocks and other stems. Dictionary entries, grammatical tags and dependency links are withheld from the reader.

In the Latin Index Thomisticus training text, the reader assigned the endings correctly **69.3%** of the time, against 50% by chance. Even when neither possible answer repeated either neighboring final character, accuracy was **66.1%**. We then used the editors' annotations to identify choices in which the two target forms had the same headword and swapping them broke recorded case or number agreement in both linked pairs. On these choices the reader reached **90.3%**. Only 27 choices simultaneously met the direct-agreement and no-identical-ending conditions, so the two explanations cannot be separated within that narrow subset.

| Historical control | Choices / blocks / distinct stems | Correct | Gain in bits per choice |
|---|---:|---:|---:|
| Latin, all | 10,622 / 228 / 392 | 69.3% | .137 |
| Latin, no identical neighboring ending possible | 4,591 / 227 / 254 | 66.1% | .114 |
| Latin, directly linked and agreement distinguishes both forms | 2,572 / 183 / 119 | 90.3% | .275 |
| Gothic, all | 510 / 34 / 52 | 55.8% | .020 |
| Gothic, no identical neighboring ending possible | 377 / 34 / 31 | 55.9% | .011 |

The Gothic group interval for overall accuracy ran from 48.5% to 63.1%. Only twelve directly linked agreement choices survived there. The positive Latin result establishes that this restricted spelling test can detect an observable consequence of annotated grammar in one edited corpus. The Gothic result prevents treating a nonpass as evidence against a grammatical language. The overall and disjoint Latin effects survived dropping each block and each entire stem. The exact-cue and agreement subgroups are selected, overlapping populations. Their differences are descriptive.

## Next action and provenance

The preregistered gate permits a manuscript study using only what the surface makes available: paired endings, word widths, line role and preceding ending. Keep the original physical group outside training, exclude the target stem from fitting and apply the same decision thresholds. If a manuscript reader succeeds, it establishes a local spelling association. Without independently known headwords or case it cannot establish inflection or identify Latin.

Both auditors reconstructed queried fitting counts by summing over the other stems and matched all block ledgers. All four historical training-file admissions closed. Freeze b53459f5fb739849466bf52672828b8e8ec20a6a. Latin summary SHA256 dc760968a413ce50e0c05e0a8ad66cce82ad597c4ca599c274a58e2f22cf383c; Gothic adb3eebdec7d1d3faa2635ba30629f17a4a63ef939d496b1a1db59373b9ac09d. [Sources, predictions and criteria](../experiments/E2285_READABLE_ENDING_AGREEMENT.md)
