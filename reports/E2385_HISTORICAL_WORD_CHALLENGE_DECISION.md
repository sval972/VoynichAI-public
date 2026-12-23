_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2385 decision. One related word list was recovered; the result did not replicate

**The frozen estimator identified the SEABOR relative and recovered all five words with a known counterpart. It assigned wrong words to both queries whose counterparts were missing. On Kessler it declined the relative, and even when supplied the correct list it recovered zero of five keyed words.** The registered rule required both collections to pass separately. E2385 closes without advancement to uncurated text. Language identification remains closed for manuscript use. The SEABOR word-level result stands for that specific pair.

## Results by collection

The triplets below give correct, wrong and abstaining word choices out of seven. Conditional choices show what the matcher returns when the reader already knows the right list. End-to-end choices count only what the reader would report when the language is unknown.

| Collection and primary query → relative | Source-linked terms among 11 fitting words | Identical vocabulary under new alphabet | Conditional words on the genuine list | Genuine list decision and end-to-end words | Unrelated-only / broken-plus-unrelated |
|---|---:|---|---|---|---|
| SEABOR, Gangbei Zhongli → Wuxuan Huangmao | 11 | Copy accepted, 5 / 2 / 0 | 5 / 2 / 0 | Relative accepted, 5 / 2 / 0 | Abstained / abstained |
| Kessler, English → Albanian | 0 | Copy accepted, 7 / 0 / 0 | 0 / 4 / 3 | Abstained, 0 / 0 / 7 | Abstained / abstained |

In SEABOR, all five available counterparts were recovered. Both wrong readings were forced choices on the two queries with no annotated counterpart. In Kessler, two of the four conditional errors were also forced choices on missing counterparts. The other two were wrong despite a genuine match being available; three genuine opportunities tied. Refusal at the language level prevented the four wrong readings from being reported end to end. There were zero wrong-language admissions in the two genuine offers and zero false admissions in four all-wrong offers. The four negative offers reuse the queries and foils from two blocks.

| Collection | Baseline | Conditional genuine words, correct / wrong / abstain | End-to-end genuine words | Conditional copy words | List admissions across four offers |
|---|---|---|---|---|---:|
| SEABOR | Position | 1 / 1 / 5 | 0 / 0 / 7 | 3 / 0 / 4 | 0 |
| SEABOR | Frequency | 1 / 1 / 5 | 0 / 0 / 7 | 3 / 0 / 4 | 0 |
| SEABOR | Length | 0 / 0 / 7 | 0 / 0 / 7 | 0 / 0 / 7 | 0 |
| Kessler | Position | 2 / 5 / 0 | 0 / 0 / 7 | 7 / 0 / 0 | 0 |
| Kessler | Frequency | 1 / 6 / 0 | 0 / 0 / 7 | 7 / 0 / 0 | 0 |
| Kessler | Length | 0 / 0 / 7 | 0 / 0 / 7 | 1 / 0 / 6 | 0 |

The primary genuine-list loss was 0.4762 on SEABOR, against 0.8810 for its competing foil. On Kessler the relative scored 0.8524 and the competing foil 0.7963. Lower was better; neither Kessler candidate cleared the fixed 0.7380952857142857 threshold. All matched baselines declined both genuine offers, both copies and all four negative offers. Full counts and missing-counterpart errors · [Frozen block decisions](../results/E2385/decision.json)

## What the difference can tell us

The custodian selected five expert-linked and two genuinely absent held counterparts per collection. It selected the eleven fitting words without controlling their fraction of genuine counterparts, and furnished no word pairing labels. Only after the predictions and grade were fixed did the custodian count the source-linked fitting terms. SEABOR had eleven out of eleven. Kessler had zero. Both queries had the same number of held opportunities, but only the first fitting set provided actual cognates from which a shared sign correspondence could be learned. Collection, languages, training content and notation changed together. This comparison cannot tell which change caused the difference. Typological or transcription cues may also help choose a list. Post-release counts and eight Glottocodes


## Audit and decision


