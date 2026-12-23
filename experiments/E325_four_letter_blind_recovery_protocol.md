_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E325: blind recovery and heldout prediction in the qualified four-letter family

## Scope frozen before generation

Reuse sealed E324's 48 distinct exact conditional profiles over 21 raw outputs
(Greek glyphs, lengths zero through two), B=2, background=1/5, no spelling rules.
Each observable class has 24 coherent source/key descriptions. Uniform prior
over 1,152 descriptions gives uniform prior over 48 classes. The same finite
output conditioning is used for generation and inference; no natural corpus,
unknown writing channel, language, semantic anchor or native split is examined.

Generate all 48 classes with seeds 6011 and 6012 (actual seed 100000*class+seed):
96 worlds, 192 training and 64 reserved outputs per world, 24,576 draws total.
Exact integer categorical sampling from rational probabilities. Keep training,
reserved outputs and answers in separate files. Decoder reads training only,
uses n=1,8,64,192 and saves each world's four decisions separately. No truth
labels, heldout contents, original word lengths or dictionaries enter fitting.
All ties retained. Scientific fixtures cover unequal prior multiplicity,
unsupported data, empty data, exact underflow and hierarchical joint prediction.

recomputes all likelihoods by sequential products rather than count powers,
grades unique observable-class recovery, and scores the full 64-output heldout
joint density under unchanged training weights. Compare to uniform-class joint
density. Sum_h posterior_h * product_j p_h(y_j), never product of marginals.
The trained/uniform joint ratio is at most 48 (about 5.585 bits for the entire
heldout sequence), by a bound on reweighting this same supplied family.
No original-word accuracy or unique source-letter key is claimed.

## Registered predictions

1. All 384 training decisions and 384 heldout joint forecasts agree exactly
   with the independent sequential reference; all 12 scientific fixtures pass.
2. All class posteriors normalize; every individual-description posterior is
   at most 1/24; all forecasts retain the 48-fold reweighting bound and ties.
3. At least 72 of 96 worlds uniquely recover the true observable class at n=192.
4. At least 72 of 96 worlds improve heldout joint density versus uniform at n=192.
5. Operational: generator and decoder each <=300 s / peak 512 MiB; evaluator
   mathematics <=300 s plus separately recorded prior-hash retention time.

Failure of recovery predictions is a retained negative result, not a reason to
change sample sizes, profiles, seeds or scoring. No confidence threshold is
selected here. A true-source-outside-family refusal control must follow before
any broad source-identification confidence claim. CPU, per-world checkpoints,
<100 MB expected output. Physical storage fault stops the run. E324 sealed
inputs and all prior failures remain unchanged.
