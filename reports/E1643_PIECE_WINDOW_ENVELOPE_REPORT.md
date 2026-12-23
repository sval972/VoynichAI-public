# E1643 — Learned piece probabilities leave too few literal ii pairs

## Plain-language account

A previous model learned how spelling pieces are written and
how wide those pieces tend to be. It produced too few repeated
i signs. We asked whether pieces could produce more repeated
signs if they were allowed to depend on each other in any way,
while keeping those fitted spelling and width probabilities.

The answer for the expected ii count is bounded. The observed
rate is about 133 to 135 per 1,000 words. Even the upper limits
are about 97 to 104. Both transcriptions clear the registered
margin. This rules out repairing the fitted model's expected
ii rate solely by changing how its pieces interact. It does
not identify the physical pieces or what the words mean.
Next test whether freely choosing among the model's existing
width plans can account for both the single-i and ii rates.

## Frozen evidence

All rates are per 1,000 retained words, with physical groups
weighted equally. Only ii was registered for a decision.
The roles, literal lengths and hidden width prior are given.
The complete piece marginals come from other physical folds.

| Witness | Words / groups | Observed ii | RESET | Highest possible expected ii | Excess [group-resample range] |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL EVA | 5,000 / 43 | 132.754 | 94.217 | 96.656 | 36.097 [12.205,63.532] |
| IT EVA | 12,676 / 45 | 134.703 | 99.512 | 103.578 | 31.126 [7.576,56.439] |

The corresponding lower limits are 93.972 and 99.058.
All multi-sign-plan support gates pass. The actual width
plan was in the fitted menu for 4,853 and 12,453 words.
No score depends on that diagnostic.

The bound concerns expected window counts, while the observed
counts are finite. The two views share physical material,
and the group ranges are descriptive. For ii the bound is
also attainable in the relaxed family, as a mathematical
corollary. At each boundary use a coupling attaining the
binary endpoint limit and then sample the complete chunks
conditioned on those endpoints. Consecutive pair laws have
the same intermediate chunk marginal. Joining their
conditional laws along the chain preserves each pair law,
so all ii boundary terms can attain their maxima at once.
This does not assert joint attainability for longer windows
or a historical way of writing them.

Single-sign counts also differ under the fixed model.
Observed i rates are 309.850 and 314.222, while the fixed
expectations are 256.183 and 272.841. Observed e rates are
440.027 and 429.765 against 541.245 and 531.238. These are
descriptive and motivate separating the fitted width prior
from the complete piece distributions. Full window tables
for lengths one through four and both signs remain in the
closure. No physical units, meaning or certified intermediate
breakthrough.

The audit agrees on the exact window estimates, width
weights and source identities. Maximum float difference
2.842e-14 in a resample. Producer 10.11 s and auditor 10.77 s,
under 151 MB. Two derived TRAIN passes closed. No protected,
raw, image or external access. See the
[protocol](../experiments/E1643_PIECE_WINDOW_ENVELOPE_PROTOCOL.md)
and closure.
