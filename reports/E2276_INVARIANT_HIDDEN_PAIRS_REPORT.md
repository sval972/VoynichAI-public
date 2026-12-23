# A word-identification gap survives some opportunity controls, with limited common support

## Plain-language account

Two readable texts gave the word-identification model more correct answers than two Voynich transcriptions. We asked whether that difference came from an arbitrary choice of hidden word pairs or from having more examples to learn from. We included every possible pair, weighted so that words in large candidate sets could not dominate simply by being paired many times. We then compared cases with similar training counts, numbers of usable neighboring words and prior exposure to those neighbors.

Gothic retained an advantage of **18.0 percentage points over IT and 21.1 over FSG**. Latin retained a **23.0-point advantage over IT**. All three met the forecast, leave-one-group-out, uncertainty and support requirements. Latin against FSG gave a 23.5-point difference, but only 29.5% of opportunity mass overlapped, below the required 35%. The ZL comparisons had too little support for a decision.

| Reading versus control | Overlap | Matched manuscript / control accuracy | Difference and 95% group range | Overlap after also matching width |
|---|---:|---:|---:|---:|
| IT versus Gothic | 36.3% | 54.8% / 72.7% | +18.0 points [5.9, 28.6] | 15.1% |
| IT versus Latin | 36.8% | 50.5% / 73.5% | +23.0 [12.9, 30.7] | 23.2% |
| FSG versus Gothic | 35.1% | 51.9% / 73.1% | +21.1 [7.3, 33.0] | 12.3% |
| FSG versus Latin | 29.5% | 49.1% / 72.6% | +23.5 [11.1, 36.1] | 12.5% |
| ZL versus Gothic | 27.5% | 64.2% / 65.1% | +0.8 [−15.7, 16.7] | 11.4% |
| ZL versus Latin | 26.5% | 67.2% / 73.2% | +6.0 [−14.2, 22.9] | 12.7% |

Adding a word-width match left **every comparison below the support requirement**. The width-matched point differences for IT and FSG ranged from 10.0 to 18.4 points. Their magnitude cannot substitute for the missing comparable cases. The registered criterion across both panels and all four primary comparisons failed.

## What the comparison resolves

Any consistent one-to-one change of character names with word boundaries kept fixed leaves this all-pair measurement invariant. It preserves which spellings are equal, which are one edit apart, and how often neighboring words occur. Thus the measured differences among these particular samples cannot arise just from choosing different names for the letters in the same text. Different languages, corpora, genres, layout, segmentation and transcription units can change the underlying samples. These controls cannot identify or exclude the manuscript's language or a historical cipher family.

Equal physical-group weighting and fixed-score resampling account for repeated pairings inside groups. They leave the uncertainty from choosing these corpora and from fitting and selecting the procedure. The restricted comparisons apply only to the overlap. No common cross-representation breakthrough is established.

## Verification and next action

The implementation reproduced all-pair tables under a complete known recipherment. Exact enumeration verified odd- and even-sized pairing weights. A planted difference caused only by available evidence disappeared after matching. Producer and auditor matched every source table and comparison. Twelve scoped source admissions closed. Summary SHA256 2e505a4f521ae473e57738a365865ad5d4d582f3bedc6962aa12307c828288ba. Freeze 1aea3577d386451b07242d054ff703b0b4e108b4. [Protocol](../experiments/E2276_INVARIANT_HIDDEN_PAIRS.md)

The next experiment should change a known confound by construction. Present the same readable passages in their sentence divisions and reflowed into the manuscript's recorded line lengths, including the omitted word at each line start. A paired result would show how much the page and line conventions themselves change recoverability. It would also preserve the distinction between a layout explanation and a difference in the underlying words.
