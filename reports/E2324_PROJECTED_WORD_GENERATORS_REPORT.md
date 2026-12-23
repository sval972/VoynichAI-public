# Neighboring signs predict new words, but independent word draws miss repetition

## Plain-language account

Earlier comparisons gave the model the actual sign-pair counts from the leaf it was trying to explain. We removed that advantage. Each rule learned on other physical leaves and received the same sequence of sign-rendering widths for the word to predict. We compared choosing each sign by position, also conditioning on its preceding sign, and sometimes reusing an entire word seen in training.

| Rule | Bits per complete word, lower is better | Expected words already seen (actual 1,951) | Expected equal-word occurrence pairs (actual 2,094) |
|---|---:|---:|---:|
| Sign position | 9.200 | 515 | 207 |
| Preceding sign and position | 7.193 | 1,497 | 812 |
| Add whole-word reuse | 7.110 | 1,843 | 928 |

Using the preceding sign gained **2.01 bits per word**, at least 1.95 after any single leaf-group omission. It also reduced the cost of the 716 unfamiliar words from 14.25 to 12.45 bits. Adding whole-word memory improved the overall score by 0.082 bits, below the registered 0.10 threshold, and raised the unfamiliar-word cost to 12.95 bits. Its other-fold fitted weights ranged from 0.272 to 0.321.

Whole-word memory brought the fraction of familiar words within 2.93 percentage points of the observed fraction under every group omission. Even so it produced only **44.3% of the observed equal-word pairs**. All three mechanisms failed the combined calibration test. The sample comprises 2,667 words in 43 groups, selected for an exact cross-transcription conversion. These are conditional predictions about recorded spelling. They identify neither a language nor a word meaning.

A promising next distinction concerns *how* several occurrences share a word choice. A local vocabulary that gradually reinforces earlier choices and an occasional switch that forces every word of a given template to be identical can predict exactly the same one-word distribution and equal-pair rate. They predict different rates of triple repetition and different probabilities for the observed word sequences. Testing them at a matched pair rate can separate those explanations.

[Protocol](../experiments/E2324_PROJECTED_WORD_GENERATORS.md), freeze `0e67c40262fc63b1838cc62c9e9f6157c3858d3b`. Results, SHA256 `6872538a1a7e650f60e00b53777892901ba52d5ab08d4dc59600475b543b67ab`. Forward and backward collision calculations agreed, with tiny exhaustive normalization checks. All eight input passes closed.
