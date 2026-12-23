# E476 — Truncated key lists can agree unanimously on wrong new words

Among 9,807 known TRAIN continuation word/view queries, 520 had a single reading shared by every key in a censored candidate list. Fifty-three of those unanimous readings were wrong (53/520, about10.2%). They remain explicitly uncertified partial-list agreement. This demonstrates that agreement among the keys returned so far cannot substitute for coverage of the true key or a complete search.

All 1,351 complete model-unique readings were correct. A further101queries had proved ambiguity, 162were covered but had no returned keys from their censored search, and 7,673contained at least one unit unseen in the supplied clues and therefore abstained. These categories exhaust all9,807queries. Two cyclic wrong-target comparisons matched complete unique predictions because consecutive query words were literally identical; such coincidences were retained.

| Text | View | Queries | Unseen-unit abstentions | Complete unique correct | Uncertified unanimous | Wrong unanimous |
|---|---|---:|---:|---:|---:|---:|
| udhr-san.txt | CODEPOINT | 429 | 271 | 158 | 0 | 0 |
| udhr-san.txt | BASE_MARK | 662 | 581 | 41 | 0 | 0 |
| udhr-san.txt | DEVANAGARI_VIRAMA | 699 | 632 | 0 | 0 | 0 |
| udhr-nep.txt | CODEPOINT | 629 | 359 | 270 | 0 | 0 |
| udhr-nep.txt | BASE_MARK | 737 | 676 | 0 | 46 | 0 |
| udhr-nep.txt | DEVANAGARI_VIRAMA | 740 | 690 | 0 | 46 | 4 |
| udhr-hin.txt | CODEPOINT | 1109 | 488 | 621 | 0 | 0 |
| udhr-hin.txt | BASE_MARK | 1162 | 962 | 0 | 180 | 22 |
| udhr-hin.txt | DEVANAGARI_VIRAMA | 1166 | 970 | 0 | 180 | 22 |
| udhr-mar.txt | CODEPOINT | 701 | 440 | 261 | 0 | 0 |
| udhr-mar.txt | BASE_MARK | 882 | 787 | 0 | 0 | 0 |
| udhr-mar.txt | DEVANAGARI_VIRAMA | 891 | 817 | 0 | 68 | 5 |


The 1,351 complete unique predictions are a controlled consequence of retaining the valid true key in complete correct-crib searches; they are not a measured Voynich decoder accuracy. Multiple keys can agree on one word without a unique key. Conversely, disagreement between two valid candidate predictions proves model ambiguity even if the list is incomplete.

All four documents and all three unit views were retained. Queries are every eligible source-order word after the last crib, with duplicates preserved. These words were already exposed reference TRAIN material in E468; this is continuation generalization under a known encoding, not pristine validation, independent translations or period handwriting. Unit views can select different words, so pooled ratios do not isolate segmentation or rank languages.

Ten classification fixtures passed. An independent audit reconstructed every source index, candidate-reading set, abstention, truth comparison and wrong-target control, including80,214direct key/word reconstructions. It used immutable E475 candidates; no inference rerun or new key choice was made. The true words were used only to assess predictions, not to select a preferred key or correct its values.

Outputs were bound before audit. Producer body0.89seconds; guarded execution/audit3.01/3.07seconds, no physical storage events. No native/protected text, images, language claims, model training, GPU, Azure, network or publication.

Next retain this caution in the research strategy and internal methods paper: a decoding proposal must report search completeness, unseen-unit coverage, alternative readings and genuinely new predictions. A manuscript crib also needs independent picture/inscription and reading evidence; numerical agreement alone cannot establish its meaning.

## Plain-language explanation

**Question.** Do possible keys learned from a few known words work on additional words?

**Approach.** We kept every candidate key and asked it to read later words, refusing words with unfamiliar units. We separated complete searches from searches that had stopped early.

**Findings.** Complete-search agreement was correct in the known controls. But53words had unanimous yet wrong readings from incomplete candidate lists. Most words could not be read because the clues had not covered their units.

**Limitations.** These are known-text controls, not manuscript translations. Agreement can be misleading when the right answer has not entered the candidate list.

**Next step.** Require new-word predictions, coverage and alternative readings when assessing any proposed manuscript key.

[Protocol](../experiments/E476_INFERRED_KEY_CONTINUATION_PROTOCOL.md), [summary](../results/E476/v1/summary.json), independent audit.
