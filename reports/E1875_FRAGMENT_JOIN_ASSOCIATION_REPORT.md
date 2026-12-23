# E1875 - Within-word sign association improves fragment joins

## In plain language

We asked which signs tend to touch when two familiar fragments
form an unfamiliar word. One forecast favored pairs of signs seen
inside words. Another favored pairs across recorded spaces. The
individual fragments and cut widths had the same probabilities
under both rules. Only the association between touching signs
could change.

The within-word rule forecast unfamiliar body words and endings
better in both transcriptions. The smallest gain was at ZL
endings, where the lower uncertainty bound is close to zero.
The rule still produced too few unfamiliar endings that split
into familiar complete words. This supports a spelling constraint
on the join. A follow-up will check whether the same association
maps distinguish recorded spaces from matched cuts inside words.

## Frozen evidence

**FRAGMENT_JOIN_WITHIN_WITHIN**. All role and source support
gates pass. The minimum paired fitting-map counts are 1,929 ZL
and 4,970 IT. The maps see exactly one inner and one across
sign pair for each shared training opportunity. Scores are bits
per novel word, equal physical-group means and 2,000 draws.

| Role and contrast | ZL [range] | IT [range] |
|---|---:|---:|
| Final WITHIN minus BASE | +1.70028 [1.01894,2.48226] | +1.58473 [1.22146,1.96059] |
| Final WITHIN minus NORMAL | +.05286 [.01027,.09570] | +.15579 [.10498,.21415] |
| Final WITHIN minus ACROSS | +.03503 [.00014,.06932] | +.04692 [.02053,.06920] |
| Body WITHIN minus BASE | +1.93307 [1.55979,2.33208] | +1.31994 [1.14426,1.50624] |
| Body WITHIN minus NORMAL | +.07861 [.03290,.12416] | +.11421 [.07781,.15424] |
| Body WITHIN minus ACROSS | +.07146 [.03814,.10511] | +.04254 [.02645,.05807] |

All required deletions and all-word guards pass. ACROSS also
beats NORMAL on IT novel body and final words, and misses
those two criteria in ZL. The compared maps use the same
fixed association strength. Each complete branch has one
tuned rate against BASE, with equal role weighting. The
centered correction preserves the probability of each
fragment at a fixed cut.

| Witness | Diagnostic | Observed | WITHIN median | Pass |
|---|---|---:|---:|---|
| ZL | Novel final | .38458 | .38926 | yes |
| IT | Novel final | .31138 | .30712 | yes |
| ZL | Complete split among novel finals | .48653 | .26568 | no |
| IT | Complete split among novel finals | .59705 | .32629 | no |
| ZL | Adjacent-sign association | .16686 | .15407 | yes |
| IT | Adjacent-sign association | .16045 | .14253 | no |

The IT association observation is above the simulated range.
No model passes all three checks in both witnesses. Widths are
supplied. The preference refers to the relative fit of the
two sign-pair maps. The location of an actual original space
or joining operation remains unknown.

## Audit and closure

Independent AUDIT_PASS at maximum difference 1.78e-15.
Producer 32.9 seconds and auditor 35.6. Both exact E008
TRAIN passes closed. No raw, historical, protected, image
or outside access. [Protocol](../experiments/E1875_FRAGMENT_JOIN_ASSOCIATION_PROTOCOL.md)
and closure.
