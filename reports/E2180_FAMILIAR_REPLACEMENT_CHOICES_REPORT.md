# E2180. Most of the replacement forecast gain comes from familiar-word probability

## Plain-language summary

Earlier tests showed that models using the whole word predicted
a changed sign better than ordinary sign frequencies at that
position. We gave every model the same list of familiar word
choices and added a comparison that knew each candidate's exact
frequency in its word role. Neither context model clearly beat
that frequency comparison. In the cases with multiple familiar
candidates, about 78% to 85% of the earlier gain over position
frequencies came from giving more probability to familiar words.

This explains much of the earlier numerical improvement for
the particular held training cases. It leaves how a new sign is
chosen unresolved. The next test asks whether the word between
two related spellings supplies that sign more often than a
shape-matched page inventory would predict.

## Fixed comparisons and decomposition

Use the same original E2178 geometry, held folds and legal
replacement lists. Narrow the primary target set to familiar
outcomes with at least two different fitting-known candidates.
Both frozen supports pass, with 35 ZL events in 17 physical
groups and 114 IT events in 27. LEXICAL uses same-role complete
word counts with a half-count per legal candidate. All observed
and possible spellings in the stronger comparison were known
to the corresponding fitting fold. No target order or sign
probability is fit in the held groups.

| Primary comparison | ZL bits and group interval | IT bits and group interval |
| --- | --- | --- |
| Typed versus same-role word frequency | 0.038 [−0.612, 0.515], open | −0.118 [−0.284, 0.037], open |
| Grouped versus same-role word frequency | 0.144 [−0.198, 0.446], open | −0.061 [−0.192, 0.055], open |
| Word frequency versus position frequencies | 0.236 [−0.176, 0.727], open | 0.312 [0.073, 0.562], positive |
| Grouped versus typed | 0.107 [−0.125, 0.419], open | 0.058 [−0.020, 0.148], open |

On these same cases, typed and grouped full choice gains
decompose as follows. All are equal physical group means
in bits relative to the position-frequency baseline.

| View and law | Full gain | Familiar-list probability | Within the familiar list |
| --- | ---: | ---: | ---: |
| ZL typed | 1.649 | 1.375 | 0.274 |
| ZL grouped | 1.753 | 1.373 | 0.381 |
| IT typed | 1.281 | 1.087 | 0.194 |
| IT grouped | 1.328 | 1.077 | 0.252 |

The typed and grouped context gains over word frequency remain
open even in the within-line companion. Grouped versus typed
is positive in within-line IT, with the corresponding ZL
comparison open. For the unrestricted 64/170 outcomes, the
four E2178 mean gains reproduce exactly within numerical
tolerance. The new decomposition applies to its stricter
familiar-choice cohort and does not assess unseen-word skill.

## Verification and custody

Classify OPEN_OR_MIXED. The alternatives explain a substantial
part of the apparent context improvement with familiar-list
weighting. The group intervals leave true within-list gains or
losses open. No lexical meanings, actual transformation or
certified intermediate breakthrough follow.

Both phases read exact strict E008 once and closed their
precise source scopes. Independent role/site and normalization
checks and reconstructed group inference passed. Maximum
producer/auditor difference was 9.77 × 10⁻¹⁵. Phase compute
was 16.36 and 16.08 seconds. No protected data entered.

[Protocol](../experiments/E2180_FAMILIAR_REPLACEMENT_CHOICES_PROTOCOL.md) ·
Closure
