_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1346 — Free-generation repeat shortfall tracks line inventories

4 November 2026. Cycle 55 block 1. Freeze `5b62bda0d3`.
Both models `INVENTORY_LINKED_UNDERPRODUCTION`. Independent `AUDIT_PASS`.

## Plain-language account

Earlier free-generation tests found that two local spelling models
produced too few matching words on different lines. We used the same
sealed generated lines to check exact repeats at neighboring positions.
The generators had produced their own letters, spaces and line lengths.

Voynich has about 11 to 12 immediate repeats per 1,000 neighboring
pairs after the first word is omitted. The two generators produced
medians of about four to five. We then asked how many repeats each
line's words would yield if rearranged among slots of the same length.
That reference gave about 11 to 12 expected repeats in Voynich and
about four to five in the generated lines. The remaining allocation
differences stayed inside their registered cohort ranges and margin.

This identifies which measured component tracks the repeat shortfall
for these two models. Their generated lines offer too few opportunities
for a repeat, even before accounting for the order of the words.
The comparison cannot yet separate the effects of overall vocabulary,
line extent, length order and repeated words within a line. It gives
no particular copying rule, language or intermediate breakthrough.

Next, check whether the inventory deficit survives accounting for
each corpus's word frequencies within the same physical group. A
length-matched reference that reallocates whole words among lines
can distinguish a broad vocabulary mismatch from a failure to put
the same words together on a line. Screen E188 and E1287 before
registering any new analysis. Their original scopes stay closed.

## Frozen evidence

All rates are per 1,000 adjacent pairs in the tail, including unequal
lengths in the denominator. Group rates have equal weight. Generated
values show the median and central 95% range across all 39 cohorts.

| Reading and condition | Immediate repeats | Inventory reference | Allocation residual |
| --- | ---: | ---: | ---: |
| ZL observed | 11.987 | 12.260 | −.273 |
| ZL RESET | 4.254 [1.827, 8.139] | 4.451 [2.967, 8.282] | −.504 [−1.830, 1.544] |
| ZL CONTINUOUS | 3.993 [2.751, 7.771] | 4.852 [3.945, 7.461] | −.644 [−2.059, 1.275] |
| IT observed | 11.241 | 11.202 | .039 |
| IT RESET | 4.641 [3.320, 6.317] | 4.475 [3.797, 5.570] | −.058 [−1.153, 1.296] |
| IT CONTINUOUS | 4.672 [3.230, 6.058] | 4.879 [4.114, 5.457] | −.082 [−1.209, .601] |

Both raw and inventory rates flagged underproduction in every
model-reading case. All allocation residuals were inside their
finite cohort intervals and within one repeat per 1,000 pairs of the
corresponding median. This is the registered decomposition, with a
conditional reference using the observed or generated inventory and
length sequence. The finite intervals do not establish equivalence
or independent replication.

## Verification and closure

Fifty-four focused checks passed. The audit counted pair equality
independently and reproduced the numeric packet byte for byte. It
retained all 2,257 observed identities, 176,046 accepted generated
lines and 46,335 rejected-attempt counts. Both phases used the same
two derived TRAIN frames and 780 pinned generated checkpoints once.
All read journals match the registered hashes. No old model engines,
raw sources or protected material were accessed. Producer and audit
took 18.09 and 12.67 seconds. Both compressed result packets are
The secondary window was unavailable.
