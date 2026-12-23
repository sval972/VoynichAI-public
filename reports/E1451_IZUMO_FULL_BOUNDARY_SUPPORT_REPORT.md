# The published stock misses next-word signs and misweights allowed ones

4 November 2026. Cycle 76 block 2. E1451 frozen at `afba75537b`.
SUPPORT_GAP, STOCK_WEIGHTS_USEFUL, EMPIRICAL_ADVANTAGE.
AUDIT_PASS.

## Plain-language account

We tested the full set of signs that Izumo's published shelf
can draw at the start of a word. For each boundary outside
the original fit, we used the preceding word's last sign
to pick the published compartment. We counted observed signs
missing from compartments the stock actually has. Then, only
where the observed sign was available, we compared the stock's
weights with equal weights and with weights learned on other
training folios.

About 11% of starts were forbidden when each physical group
counted equally. The largest missing transition was a word
ending in `y` followed by a word starting with `l`. On
allowed starts, the published weights were better than equal
weights. The weights learned from other training folios
were better still. A complete word test can now locate
failures that occur after a legal start.

## Observations

| Witness | Parsed | Represented (groups) | Allowed | Forbidden | Missing addresses | Forbidden rate and 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 4,917 | 4,873 (42) | 4,271 | 602 | 44 | .10766 [.09228, .12449] |
| IT | 11,766 | 11,658 (44) | 10,088 | 1,570 | 108 | .11207 [.09734, .12732] |

The rate gives equal weight to physical groups. Pooled rates
were .12354 ZL and .13467 IT. The 15 represented terminal
addresses forbid 71 observed ordered pairs in ZL and 106 in
IT. The most frequent include `y→l` (173 / 406), `y→r`
(47 / 116), `l→l` (41 / 99), and `n→a` (34 / 111).
These are witness observations and can refer to the same
manuscript occurrences. The independent calculation
reproduced E1450's exact q probabilities, represented target
counts, and 44 / 85 forbidden q observations.

On allowed targets only, equal-group bits per target with
paired 95% resampling intervals were as follows.

| Contrast | ZL | IT |
|---|---:|---:|
| Stock minus uniform on the same allowed signs | .30750 [.25343, .36202] | .28796 [.23295, .35050] |
| Off-fold empirical minus stock on the same allowed signs | .18927 [.03502, .33324] | .18284 [.04797, .30777] |

All three registered rules passed. The empirical forecast
uses the stock's exact allowed set and learns only weights
within that set. These conditional scores cannot compensate
for forbidden observations. The audit reproduced all 16,683
parsed boundary identities and all 14,359 allowed scores,
with alternate projection and exact rational ratios.
Six derived passes closed. Known external fit groups f2 and
f7 remained excluded. The original stock and its source
records were preserved.

## Inference and next decision

The exact inventory misses a material share of the observed
starts in this projection. Its weights retain useful
information while leaving an independent allocation deficit
on allowed outcomes. This narrows what the frozen apparatus
can explain outside its fit. It does not establish a cause
for the discrepancies or reject all material constructions.
The data are reused TRAIN, the witnesses share a manuscript,
and the result falls below the intermediate breakthrough
standard.

Close the initial-unit scope. Screen exact complete-word
paths under the carried stock outside f2 and f7. Keep the
same original terminal contexts and locate the first zero
transition. Distinguish an unavailable emitted sign from
an available sign with an impossible stop or continuation.
Use the eligible word's true boundary only to specify the
observed event sequence. This can test whether the boundary
omissions account for most exact support failures or whether
the stock also fails within words that start legally.
