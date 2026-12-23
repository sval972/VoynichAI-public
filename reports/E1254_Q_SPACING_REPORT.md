# E1254 — Joining uncertain gaps leaves too few informative switch comparisons

4 November 2026. Cycle 36 block 5. Freeze `d661de6c20`.
Outcome `UNASSESSABLE_CONTEXT_CHANGE_SUPPORT`, independent `AUDIT_PASS`.

## Plain-language account

We asked whether the context-switching test could be assessed under
both original readings of uncertain spaces in a predefined set of ZL
training lines. One policy splits uncertain gaps and the other joins
them. Both kept the same sequence of transcribed glyphs. We required
both policies to use the same eligible lines.

The split policy had 16 matched sets where the number of switches
could change. The join policy had nine, short of the required twelve.
The audit verified the counts and both aggregate scores were withheld.
Joining the gaps changed the number of available comparisons. We
still cannot say whether a switch effect would survive both policies.

This closes the paired spacing comparison. The next cycle should
look for a separate prediction that distinguishes whole-form spelling
constraints from local glyph transitions.

## Frozen evidence

| Measure | Original split | Original join |
| --- | ---: | ---: |
| Paired admitted lines | 520 | 520 |
| Eligible word slots | 4,690 | 3,923 |
| Eligible changed-context cross-line links | 231 | 144 |
| Retention-variable matched sets / physical groups | 24 / 11 | 14 / 7 |
| Switch-variable matched sets / physical groups | 16 / 10 | 9 / 7 |
| Switch links in variable sets | 30 | 14 |
| Over-cap sets | 0 | 0 |
| Joint support gate | Pass | Fail |

The source supplied 525 paired loci in 41 groups and 686 earlier
exclusions. The grouped-alphabet eligibility check excluded five
paired loci. Within-page order, unspaced glyph identity and original
policy membership were verified. The support rule requires at least
twelve variable sets and six physical groups for both endpoints in
each policy. Only the join switch set count failed. No effect, tail
or likelihood comparison was computed in either policy.

Producer and auditor used separate token segmentation paths and
separate exact allocation algorithms. The archived outputs are
byte-identical. Both receipts and hashes were verified. Two exact
derived TRAIN frame passes are closed. The variable-gap population
is separate from strict ZL and supplies no missing IT counterparts.
These policies describe the same witness, and neither is verified
as physical spacing. No intermediate breakthrough is certified.
