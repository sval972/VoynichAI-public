# Predicting the next word from a dictionary or from productive editing

## Plain-language account

We built two generators that share their supply of new words and their probability of exactly repeating an earlier word. When they try a one-letter variant, one generator can use any legal edit, including a new spelling. The other can use only related spellings licensed by a two-choice table learned on separate training groups. The models see a line from left to right. A separate set of pages determines their common mixture rates.

On invented texts with stable spelling partners, the lexical rule beat productive editing by 0.141 and 0.125 bits per word at the two manuscript sample sizes. On texts that regularly introduced new roots and gave them a productive suffix, editing beat the lexical rule by 2.630 and 2.037 bits. All 43/45 held physical groups contributed different forecasts. These were deliberately discriminating examples, and the single generated cohort used in this first run does not qualify a joint production result. No manuscript was opened.

Independent full-probability checks sum to one across all possible strings in a small alphabet, including when all short strings are already in the line and when a table has no licensed child. The exact-repeat outcome probabilities agree across the three causal laws. A 36,000-draw check also matched direct joint word probabilities. Full archive dispatch, 19-cohort adequacy, cost and independent counter verification are the second preparation block; then execute or park. See experiments/20261123_CAUSAL_LEXICAL_EDIT_DECISION.md.
