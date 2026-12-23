# Repetition persists after a single locked spelling is ruled out

## Plain-language account

Two explanations can predict exactly the same rate of matching word pairs. In one, using a spelling makes it a little more likely to appear again among words of the same shape on the leaf. In the other, a whole set of same-shaped words is sometimes assigned a single spelling; otherwise the words are chosen independently. We fitted both explanations on other leaves. They predicted **2,119 identical pairs**, close to the 2,094 observed.

Three-word repetitions and mixed groups distinguish the mechanisms. There were **4,187 identical triples**. Gradual reinforcement predicted 3,307; occasional locking predicted 9,176. Locking overshot by at least 73% under every single-group omission. Reinforcement came much closer, but its predicted total fell to 64% of the observed total under one omission, below the 75% requirement.

We then tested 2,061 positions for which the other words of the same shape on the same leaf already included *two different spellings*. Whole-group locking is impossible in those cases, at any fitted locking rate. The actual word repeated a spelling in that group **1,066 times**, compared with 646 expected for the locking model and 1,311 for gradual reinforcement. The reinforcement rule predicted the actual word better by **0.145 bits per position** with equal weight per group; every single-group omission retained at least 0.097 bits. This is a conditional comparison on reused observations.

The complete joint score improved over locking by only 0.028 bits per word, below the required 0.05. The result distinguishes the two conditional predictions and identifies a substantial problem for occasional locking. It leaves the broader generator unresolved. A shared local vocabulary and direct copying can both cause repetition; the calculation does not distinguish their historical origins.

[Protocol](../experiments/E2325_LOCAL_WORD_REINFORCEMENT.md), freeze `85ae1cd823b9e3cf58b911a7f64f8f4d572b1aa2`. Results, SHA256 `fe5215bbb236b34101f6f010fdf34009dd9648c21540cd42af537ed714712858`. The audit reproduced sequential probabilities in reverse spelling order and checked cubic collision probabilities. All eight passes closed.

## Cycle 47 review

Exact sign-pair margins force much of the measured vocabulary reuse. When those margins are withheld, neighboring signs still improve word prediction. A whole-word component restores much of the familiar-word mass but leaves too little repetition. Matched-pair mechanisms separate on mixed contexts and triple counts, without passing every adequacy test. These findings motivate a narrower, distribution-free question: after both faces of one leaf already contain several spellings, can other lines predict which face gets a given word? Giving the comparison the complete test vocabulary in advance can eliminate reliance on a fitted shared background distribution.
