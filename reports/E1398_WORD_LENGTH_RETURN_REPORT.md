# E1398 — Word-length returns are unresolved at fixed adjacent pair counts

Cycle 65 block 3. `UNRESOLVED` in literal and grouped units.
Independent audit passed.

## Plain-language account

We asked whether a word-length sequence often comes back to its earlier length,
as in 4, 6, 4. A process could favor that kind of return even if the average
difference between adjacent lengths is small. For each line we compared its
actual interior length order with all alternatives that preserve the first
and last lengths and every count of neighboring length pairs.

The test had enough lines where the number of returns could change. The
literal counts had negative estimates in both transcriptions, and the grouped
counts had positive estimates. All four uncertainty ranges crossed zero and
were too wide to establish a small residual. The next question is whether
patterns learned on other groups can predict the whole length order, where
the model can use recurring three-length patterns besides returns.

## Frozen evidence

The table reports actual minus uniform expectation per 1,000 triple slots
on the statistic-varying lines, with equal group weight. All four support
gates passed.

| View and units | Variable lines / groups | Triple slots | Observed returns | Exact expected | Residual [range] |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL literal | 96 / 21 | 567 | 131 | 114907/840 | -13.480996 [-40.769928, 14.671330] |
| IT literal | 279 / 28 | 1,804 | 419 | 103685/252 | -3.948670 [-23.326573, 15.114375] |
| ZL grouped | 89 / 22 | 550 | 136 | 83333/630 | +14.421036 [-17.496706, 44.652390] |
| IT grouped | 287 / 28 | 1,828 | 441 | 6045/14 | +4.475681 [-18.412459, 26.369705] |

The representations define different lengths and admit different sets of
variable lines. Their point signs alone cannot identify the cause of a
difference. The comparison leaves other forms of higher-order length structure
open and does not establish first-order sufficiency. It falls short of an
intermediate breakthrough and supplies no language or reading evidence.

## Verification and closure

The two phases independently enumerated complete length paths from opposite
ends of the directed transition class. They matched exact path-count
histograms and original membership. Five IT literal and four IT grouped
classes exceeded the frozen queue cap and remain in the ledger. All
2,257 source line identities are preserved per representation. Two derived
numeric archive passes closed under `d9adcd77de`.
