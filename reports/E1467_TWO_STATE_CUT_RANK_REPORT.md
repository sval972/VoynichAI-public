# E1467 — The conditioned state-capacity test lacked ZL support

4 November 2026, cycle 79 block 1. `UNASSESSABLE_SUPPORT`,
independent `AUDIT_PASS`. Frozen in `e5e81cefc4`.

## Plain-language account

We asked how much information has to cross a fixed cut
inside a word to account for the signs on both sides. A
rule that carries only two hidden states across the cut
limits the structure of the table linking the two sides.
We chose a common pair of signs at the cut using only
counts from the design groups, and then checked whether
separate scoring groups contained enough examples.

The selected pair was `ee`. IT had enough words and
groups. ZL had 77 words across nine groups, below the
required 80 words and 12 groups. The test stopped at
support without calculating a native rank or uncertainty
bound. This leaves the two-state model unassessed. The
other design anchors stay recorded without trying them on
the scoring groups as substitutes.

## Frozen support

In interior words with at least six literal signs, the
cut falls after sign three. Sign two uses `h`, `k`, OTHER.
Sign five uses `d`, `o`, OTHER. Signs three and four are
both `e`. The design considered 99 observed anchor pairs
across the two views. Four met the common design gate.

| Witness | Design words / groups | Scoring words / groups | Scoring row counts | Scoring column counts | Gate |
| --- | ---: | ---: | --- | --- | --- |
| ZL | 95 / 13 | 77 / 9 | 26, 35, 16 | 45, 11, 21 | Failed |
| IT | 225 / 15 | 210 / 14 | 81, 83, 46 | 107, 41, 62 | Passed |

The minimum projected margin cleared eight in both views.
The scoring split stayed separate from the design split.
All line identities, group tables and design candidates
remain recorded. The direct singular-value calculation
and symmetric-block audit agreed on the invented rank-two
and rank-three cases. The native output hashes match.
Four derived TRAIN passes closed. No historical state
count, reading, language evidence or intermediate
breakthrough follows from the support result.

## Next decision

Close this anchor and support scope. Screen a different
word-boundary mechanism prompted by the established line-
ending contrasts. A fixed cyclic-start rule writes a
line-final form by moving exactly one sign from one edge
of an underlying word to the other. A direct-word rule
leaves the spelling unchanged. Conditional on the entire
cyclic order, these rules predict different written starts.
Fit the common rotation probabilities only to interior
words from other physical groups. Compare direct spelling,
one fixed move and the opposite move on supported line-final
forms. E030 and E046 document position effects, E049
concerns sorting, and E1341's closed partial concerns
exchanges between different words. Verify prior scope and
coverage before selecting the exact comparison. No cipher,
reading or semantic claim is implied by cyclic order.

[Protocol](../experiments/E1467_TWO_STATE_CUT_RANK_PROTOCOL.md) · Closure
