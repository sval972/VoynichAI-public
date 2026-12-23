# E073 - Exact certificates for misleading dictionary matches, v1

2026-09-24. Takes effect when its preregistration and source hashes are recorded, before any corpus diagnostic run. Motivated by E072's observed Hebrew score counterexample. Post-result mechanism audit; not a new independent confirmation or optimization study. Hand-constructed unit fixtures and analysis code may precede registration, but no corpus diagnostic outputs may.

## Fixed inputs and scope

Use four E071 fitting dictionaries/alphabets/truth permutations, E071 and E072 score-selected keys, and three already selected stages: LEV estimation (3,000 words), E071 evaluation (2,000) and E072 evaluation (2,000). All four views and both selected keys are mandatory, including exact ones. No new source text, training change, native data, proposal search, publication or language inference.

## Registered diagnostics

1. Derive each selected key's permutation on known plaintext symbols and report all nontrivial cycles in ascending-index traversal order. These are artificial-control mapping errors, never Voynich symbol readings.
2. Partition every occurrence into gain, loss, both-hit changed/unchanged bag, and neither-hit changed/unchanged bag. Gain means the true bag has no fitting-dictionary candidate but the wrong bag does. Loss reverses that. Save exact token IDs, bag strings and frequency-decoder predictions for gains, losses and both-hit changes. Count repeated target types in each category in descending frequency, lexical tie order. Gains minus losses must equal the hit-score difference. Report true word accuracy separately. A changed bag cannot decode to the exact target word under the strict bag decoder.
3. Enumerate all one-transposition neighbors of the true plaintext mapping: 666 Arabic,325 English,351 Hebrew,253 Latin =1,595. For each, compute exact hit differences and changed-bag occurrence counts at all three stages. Report numbers better/tied/worse, maximum excess and structurally unchanged cases. This is only a one-swap neighborhood, never a global optimum proof. Evaluation-stage outcomes are descriptive diagnostics and must not select future keys.
4. Construct one deterministic truth-to-selected path: visit cipher positions in ascending order, swapping the desired target into each first mismatch. Record all states and stage scores, including identity and endpoint. This truth-guided path is diagnostic only; it must never be sent to the optimizer or called a decoding method.

## Predictions and interpretation

Expect the E072 Hebrew selected key's gains minus losses to equal43 on estimation, and -53 on its evaluation interval, as already implied by sealed counts. These are reconciliation predictions, not new discoveries. Other cycle identities, repeat concentration and neighborhood counts are unknown before this run. More repeated-word support may reward a wrong mapping; whether this occurs is an observation to measure, not assume. No language-specific normalization or rule is selected from these diagnostics.

## Verification and resources

Local CPU target under3minutes including validation, output<30MB. No GPU/Azure. Independent verification uses integer count vectors and letter-count swaps instead of production sorted-string translation. Check all4,785 staged neighbor scores, occurrence partitions and path states, source/selection seals, tests and links. Include plain-language report and retain negative or contradictory results. Any improved objective/proposal method requires a new registered experiment; stop budget escalation here.
