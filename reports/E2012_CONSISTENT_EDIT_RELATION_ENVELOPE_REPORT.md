# E2012 — Two spellings still fall short in IT with a consistent relation

## In plain language

The typed-character and canonical-unit rules disagree on which
pairs of distinct Voynich spellings are near matches. We allowed
the model to choose either classification for every disputed
pair. This time the same choice had to apply wherever that pair
appeared in a transcription. We repeated the optimization on
every group resample and deletion. Even the most favorable
consistent choice left more near matches than the tested shared
two-spelling model could explain in IT. ZL remains unresolved.

## Evidence

Both scope gates pass. The shared-edge-only upper cap remains
zero in every contributing page part, so inclusion of a disputed
edge can only make the untruncated cap smaller. The exact
witness-wide minimum therefore selects each pair by its summed
signed excess, using integer group denominators. The prior
per-part floors and fixed-graph points reproduce exactly.

| Quantity per thousand opportunities | ZL | IT |
|---|---:|---:|
| Opportunities | 30,633 | 220,169 |
| Physical groups | 30 | 42 |
| Observed disputed memberships | 403 | 2,341 |
| Typed-character excess | +3.937 | +10.564 |
| Canonical-unit excess | +15.636 | +22.500 |
| Independent partwise floor | -3.348 | +3.295 |
| Consistent witness-wide floor | -0.164 | +7.445 |
| Reoptimized group-resample range | [-17.741,+13.119] | [+2.386,+11.537] |
| Reoptimized one-group deletion range | [-3.388,+5.725] | [+6.456,+8.404] |

The choice constraint raises the floor by +3.185 and +4.150.
Only IT clears the prespecified point, range and every-deletion
decision. The range summarizes 2,000 fixed physical-group
resamples with a fresh optimum in each. It does not include
full fitting or historical uncertainty.

The verdict is **IT_EXCLUDED**. It covers every consistent
relation between intersection and union of the two observed
graphs under the fixed role probabilities, independent common
seeds and two-spelling support. The bound would not cover a
different graph outside the union, role-dependent emissions
or an arbitrary new word probability law. Both witnesses
come from the same manuscript, and TRAIN is extensively reused.
This is a stronger conditional rejection, without independent
confirmation, an established language or recovered meaning.

## Verification and next decision

The two new strict TRAIN passes agree byte for byte at
`5d31c96255853f04ffca1081506b71d0f906312ef5ddb39ca6406d9aac934a53`.
Runtime was 153.39 and 160.64 seconds, with each phase below
155 MiB. Final verification reconstructs each part, checks the
zero-cap branch and replays the group multiplicities and fixed
bounds from the new numeric results and receipts. Both exact
passes close at `56e1bcefbec9c4b5664ce7c2eee9418c43c95a73`.
No older result body, additional source input, protected
material, images or outside mapping entered the study.

The edit-relation question is closed at these scopes. Next
hold target spellings and line roles fixed across both witnesses
to determine how much of the gap remains under the separately
assigned probability laws. E1964's matched complete-line cohort
and E1965's donor-visibility comparison motivate this distinct
test. Preserve both witnesses and all earlier outcomes.

[Protocol](../experiments/E2012_CONSISTENT_EDIT_RELATION_ENVELOPE_PROTOCOL.md) |
Closure
