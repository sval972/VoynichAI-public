# E1394 — Ordered interior fragments recur at both tested distances

Cycle 64 block 4. `UNRESOLVED` for the registered lag contrast.
Independent audit passed.

## Plain-language account

We asked whether nearby words share the same two-glyph sequences inside
their spellings more often than their glyph inventories predict. Each target
had two earlier words of the same length as each other. The reference shuffled
the glyphs within each word's interior and kept the inventory of every word.

In both transcriptions, the actual spellings shared more ordered fragments
than the shuffled inventories predicted, both for the immediate neighbor and
for the word two places back. The immediate neighbor showed no clear
advantage. Its point estimate was lower, but the uncertainty ranges allow
either direction. Ordinary spelling rules can also make particular glyph
sequences common across many words. A next comparison should keep actual
spellings and test whether pairing words across different lines in the same
group accounts for the extra sharing.

## Frozen evidence

Both lags use the same target, equal donor lengths and equal fragment-slot
denominators. There were 632 eligible ZL targets in 38 groups with 3,973
opportunities per lag, and 1,495 IT targets in 44 groups with 8,933
opportunities per lag. Both support gates passed. Rates are per 1,000
fragment-slot pairs with equal physical-group weighting.

| Effect | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Immediate minus inventory reference | +32.636836 [21.364814, 44.065102] | +35.880982 [27.452509, 44.950987] |
| Two back minus inventory reference | +41.343760 [30.075777, 52.702128] | +44.692938 [37.276982, 51.665759] |
| Immediate minus two back | -8.706924 [-23.301205, 5.373848] | -8.811956 [-18.999025, .992661] |

The reversal reference shows that the orientations of fragments account for
part of the observed excess. Observed minus reversal at lag one is +21.791336
ZL and +24.078455 IT. At lag two it is +28.661982 and +29.708546. In both
views and at both lags, the remaining reversal minus inventory component is
also positive. The primary difference clears neither distance rule nor the
small-gap rule. The inventory and reversal references disrupt spelling, so
their excesses alone cannot establish a dependency between words or identify
copying. This falls short of an intermediate breakthrough.

## Verification and closure

The producer calculated fragment multiplicities and exact bag expectations.
The auditor compared observed slots directly and counted labeled glyph pairs
for the expectation. Both verified the reversal and inventory decomposition
and retained all 2,257 line identities and excluded target positions. Four
derived TRAIN passes closed under freeze `184abd451c`.
