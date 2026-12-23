_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E072 - Search-budget sensitivity on reserved passages

2026-09-24. [Frozen protocol](../experiments/E072_search_budget_protocol_v1.md). A longer search improves Hebrew and resolves the English key in this run, but Arabic remains unsuccessful. A wrong Hebrew key also exceeds the true key's estimation dictionary-hit score, exposing an objective limitation.

## Plain-language explanation

We gave the program ten times as many attempts to solve the same secret alphabets. We then locked its choices and tested them on another set of passages. Hebrew improved greatly, English's remaining alphabet errors disappeared, and Latin stayed correct. Arabic still failed.

There is a second problem besides search time. The improved Hebrew alphabet is still wrong in four places, yet it gets a better dictionary-match score on the learning passage than the real alphabet. More search can therefore improve the score while preserving errors. We need to understand what the score rewards before spending more computation.

Even when the alphabet is exact, some words remain unreadable because the small dictionary lacks them or contains several anagrams. These are known-language tests with deliberately constructed ciphers. They do not identify the language or translate the Voynich manuscript. The next audit will trace misleading matches to specific word types and alphabet substitutions.

## Intervention and isolation

E071's 3,000-word estimation passages, dictionaries, hidden keys and four initializations remain fixed. Proposal count increases from 5,000 to 50,000; the same temperature endpoints now span the longer schedule. This changes cooling speed as well as proposal count, so trajectories are not same-prefix continuations. The optimizer adaptation changes only budget validation; four complete tiny-fixture replays at 5,000 steps match the original exactly.

Start selection still uses estimation bag hits only, with lower-start tie breaking. New selected keys were frozen before NUM/DEU positions 5000:6000 were materialized. Both the old frozen selected keys and the new ones are evaluated on this same interval: 2,000 words per language. The interval is disjoint from E055/E057 and E071 query selections. Related source books have prior exposure; this is adaptive development with a prospectively reserved interval, not main-manuscript confirmation.

## Common-interval results

| View | Correct words, old key | Correct words, longer search | Correct words with true key | Correct symbols, longer search |
|---|---:|---:|---:|---:|
|Arabic|32|17|1170|6/37|
|English|1721|1722|1722|26/26|
|Hebrew, final forms distinct|5|1164|1215|23/27|
|Latin, expanded ligatures|1359|1359|1359|23/23|


The true-key marker uses the same frequency-based word decoder. It is not the maximum possible contextual decoding accuracy. Every bar has denominator 2,000; no cross-language mean or percentage of Voynich decipherment is implied.

## Search and objective findings

The selected Hebrew key rises from 3/27 to 23/27 correct symbols. On the common evaluation interval, correct words rise from 5 to 1,164, with the true-key decoder reaching 1,215. However, its estimation hit score is 1,878 against 1,835 for the true key: 43 extra matches accompany 21 fewer correctly decoded estimation words (1,402 versus 1,423). This is an explicit counterexample to assuming that the highest dictionary-hit score must identify the true key on this passage.

Arabic's estimation hits rise from 940 to 1,031, while its common-interval correct words fall from 32 to 17. The true key would produce 1,609 estimation hits, so a better feasible scoring key still exists. Search failure and objective reliability are separate issues.

English now has an exact key, while its estimation hit score remains tied at 2,606 with the earlier partly wrong key. Its common-interval improvement is one word. Latin's selected key is unchanged and exact. Across all 16 new starts, four full keys are exact; all starts end at a one-swap local optimum. This is a single fixed schedule comparison, not an estimate over independent cipher seeds or corpora.

## Next decision

Stop blind budget escalation. [E073 design](../experiments/E073_design_brief.md) will decompose gained and lost matches, repeated-word concentration, key-error cycles and the true key's one-swap neighborhood. This can tell us whether a later intervention needs better proposals, a better score or both. No future objective or threshold will be chosen from the main manuscript holdouts.

## Verification and operations

24 scientific tests pass. Independent string replay verifies 800,000 proposals, 6,380 greedy neighbor scores and 56,955 accepted states. It reconstructs 20,000 token identities, 100,000 predictions and 200 block summaries, preserving all 2,854 prior hashes. [Validation](../results/E072/v1/validation.json).

