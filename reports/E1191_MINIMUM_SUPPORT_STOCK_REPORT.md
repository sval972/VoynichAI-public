# E1191 — Lower bounds on tablet stock for observed glyph events

## Plain language

We counted the smallest inventory that can make every admitted manuscript
event possible under two rules. Both use the same two-glyph address. One rule
uses a fixed stop or continue mark on each tablet. The other can use the same
tablet to continue early in a word and stop later. The counter saves tablets
only when all observed continuations in a matching cell occur before its
earliest stop.

The counter saved nine tablets in ZL and fourteen in IT, less than 1% in either
view. Even under the weaker requirement of making every event possible, the
threshold rule needs at least 1,225 tablets in ZL and 1,777 in IT for these
observed tails. This separates two possible advantages of an age counter. It can
change the length distribution substantially in the published fitted model,
while saving little stock on the training evidence here. A different route to
a compact stock is to share glyph rules between addresses. That needs a separate
predictive test because a small stock can easily allow too many events.

## Exact result and scope

Freeze `4c9c148407`. All 75,960 eligible events are covered, from 2,137 lines
across 86 witness-specific groups. Each row below is a separate transcription.

| Witness | Observed address/glyph cells | Cells with both marks | FIXED minimum | THRESHOLD minimum | Saved |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL EVA | 1,046 | 188 | 1,234 | 1,225 | 9 (0.73%) |
| IT EVA | 1,484 | 307 | 1,791 | 1,777 | 14 (0.78%) |

For 179 of the mixed ZL cells and 293 of the mixed IT cells, the stop and
continue requirements cannot be covered by one threshold. Each certificate
lists the observed ages and marks and a minimum covering set of tablets.
The interval audit recovered every certificate and event hash. Eight
source-free checks passed, including exhaustive small event sets and edge ages.
Each phase read 424,519 decoded bytes and ran in about half a second. Four
derived TRAIN passes were consumed and closed.

These are exact minima for the relaxed coverage problem, and lower bounds for
complete generators with the same addresses, glyph representation and admitted
events. The inventories can generate extra outcomes or require additional
tablets outside the observed paths. The comparison supplies the first word and
word count, excludes unsupported lines and external fitted f2/f7, and does not
fit likelihoods or identify historical stock. See
[the protocol](../experiments/E1191_MINIMUM_SUPPORT_STOCK_PROTOCOL.md),
results and
exposure closure.
