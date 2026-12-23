# E1894 - Page vocabulary leaves no reliable excess across unfamiliar words

## In plain language

A model restricted to neighboring familiar words cannot carry
a spelling influence past an unfamiliar word. We asked whether
the manuscript nevertheless has too many exact repeats and
one-edit matches across those gaps. As a comparison, familiar
words could move within the page only to locations of the same
width and line role. The unfamiliar words stayed where they were.

Neither kind of match shows a reliable excess across gaps.
The page's observed vocabulary can already account for much of
this pattern. Exact repeats are slightly less frequent than
expected in both readings, with wide uncertainty. The next
test will match pairs with and without a gap directly on the
same page, widths, roles and distance. That can distinguish a
genuine difference at a gap from differences in which pairs
the two groups contain.

## Frozen evidence

All GAP support gates pass. The readings match E1893's geometry
and adjacent counts, and the sum of the two distant panels
reproduces the distant counts and equal-group rates.

| Witness and event | Gap pairs / groups | Observed | PAGE | LINE | Observed minus PAGE group interval | PAGE upper tail |
|---|---:|---:|---:|---:|---:|---:|
| ZL one edit | 3,467 / 38 | .03694 | .04540 | .03947 | [-.02013,.00108] | .850 |
| IT one edit | 9,680 / 43 | .03802 | .03676 | .03931 | [-.00565,.00868] | .328 |
| ZL exact | 3,467 / 38 | .01268 | .01544 | .01259 | [-.00723,.00077] | .720 |
| IT exact | 9,680 / 43 | .01180 | .01256 | .01281 | [-.00503,.00393] | .564 |

No event clears the joint PAGE rejection criterion. The outcome
is **GAP_INVENTORY_RECURRENCE_OPEN**. The LINE coverage rule was
conditional on a PAGE rejection. The four LINE point residuals
are within .005.

Adjacent one-edit point excesses over PAGE are +.01123 ZL
and +.00734 IT. Uninterrupted distant excesses are +.00321
and +.00872. These were descriptive. The separate panels have
different shapes and group weights, so their difference is
not an estimate of an effect caused by a gap.

Both references receive actual familiar word inventories. This
does not explain how the page or line inventory arises. The
witnesses are two transcriptions of the same manuscript.

## Audit and closure

Byte-identical AUDIT_PASS. Producer 8.6 seconds, auditor 11.0,
each below 96 MiB. Both E008 journals and output hashes verified.
Both exact TRAIN passes closed. No protected data entered.
[Protocol](../experiments/E1894_GAP_INVENTORY_RECURRENCE_PROTOCOL.md)
and closure.
