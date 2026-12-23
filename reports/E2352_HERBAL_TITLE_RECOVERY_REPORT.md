# Most late passages lacked even one word that uniquely identified their herbal entry

## Plain-language account

We hid the titles of 189 entries in an English edition of Culpeper's herbal. We examined the first and last 64 eligible words separately. The first rule picked the word that best combined repetition in the passage with rarity in other entries. We sealed those guesses before reading the fitting entries' headings. The second rule received a list of all words that belonged to exactly one of the 196 fitting headings. It could use that list to narrow its guesses. Neither rule needed the printed names of the letters; consistent substitution of word labels would preserve the test.

| Passage and information supplied | Correct headings | Wrong headings | No named call, including ties | Precision among named calls |
|---|---:|---:|---:|---:|
| Opening, words alone | 17 | 9 | 163 | 65.4% |
| Opening, title-word list supplied | 70 | 99 | 20 | 41.4% |
| Ending, words alone | 9 | 1 | 179 | 90.0% |
| Ending, title-word list supplied | 32 | 135 | 22 | 19.2% |

Only **91 of 189 openings and 39 of 189 endings** contained a word unique to the correct heading. That is a hard ceiling for any method required to extract such a word from the passage. The late unaided method achieved 90% precision by naming just ten entries. The supplied list increased correct recoveries but also made it easy to name the wrong article. Shifting the true article labels to neighbors or halfway around the list produced zero designated matches in the late conditions and one per shift in the opening catalogue condition. A low rate on those particular wrong assignments coexists with 135 actual wrong late named calls.

None of the four conditions met the joint precision and coverage criterion. A readable herbal can discuss a plant without repeating a uniquely identifying title word in a short passage. A word can also identify an editorial heading through a modifier. These numbers apply to this edition and these windows. They do not identify a Voynich plant, assign a sound, or prove that its labels follow the same convention. Next ask whether requiring each title to be used at most once resolves the wrong article matches, and whether equally complete assignments can still be demonstrably wrong.

The [protocol](../experiments/E2352_HERBAL_TITLE_RECOVERY.md) was frozen at `ea619874a85d72925f1c19f8dec20af6e3017fd3`. Seven of the 196 fitting articles were too short for two nonoverlapping windows. Each assessment read 6,575 heading bytes across the 196 fitting intervals, at most 64 bytes per heading, with direct slice hashes. The original whole-file identity is inherited. [Results](../results/E2352/producer_summary.json), SHA256 `153f20e388019044e8ed2b96f7b57c0f6124bdc2bd7441fc337468b7425b13f0`; sealed blind predictions. Independent parsing, ranking arithmetic and prediction records agreed. These historical reading scopes are closed. No intermediate decipherment breakthrough.
