# E1965 - Extra donor coverage changes the repeat-ceiling verdict

## In plain language

On the exact same Voynich target lines, extra lines in IT can
make a repeated word visible among the clues. That reduces the
number of observed repeats that the donor lines miss. It can also
reduce the maximum number of missing repeats the model predicts.
We measured both changes and kept the target words, the model,
and all word categories fixed. The observed count fell much more
than the model ceiling. For these targets it changed the verdict
from too many missing-word repeats for the model to an observation
within its maximum. This shows how a difference in the lines each
transcription includes can change a mechanistic test. The next
study will check whether deliberately reducing donor coverage
can produce a similar effect in known writing.

## Frozen evidence

**NESTED_DONOR_CEILING_VERDICT_CHANGE**, byte-identical audit.
All 100 held parts, 38,465 target pairs and every E1964 source and
target disposition agree. The support for an IT visibility change
is 8,385 same-width target pairs in 27 physical groups.
SHARED_LOCI lets each witness use its own readings at donor loci
admitted in both. FULL adds that witness's other eligible donor loci.
The models and target counts remain fixed within each witness.

| Witness, donor scope | Observed absent repeats, pooled count | Ceiling, pooled count | Excess, equal-group rate and 95% range |
| --- | ---: | ---: | ---: |
| ZL, shared loci | 163 | 129.265 | +3.311 [.143,7.106] |
| ZL, full | 163 | 129.235 | +3.312 [.183,7.267] |
| IT, shared loci | 160 | 115.339 | +3.797 [.435,7.404] |
| IT, full | 47 | 77.704 | −1.318 [−2.196,−.354] |

Group rates are per thousand familiar pairs. IT's excess drops by
**5.115** [1.864,9.411], with all single deletions [3.774,5.399].
The observed decrease is 5.833 and the ceiling decrease is .719.
Both restricted witnesses exceed the frozen 1.000001 threshold
at the point and every deletion, with positive lower endpoints.
Only ZL still exceeds it under the full scope. ZL's change is
practically equivalent to zero.

The exact maximum under either donor mask excludes the pure
local-count endpoint for the absent-only objective. That endpoint
has zero probability on those identities. Nonnegative pair products
make it unnecessary when maximizing. All continuous combinations of
the other normalized vertices still enter the bound.

## Verification and limits

The independent pair-count and rational product paths produce
identical output at freeze b7bf824494. E1964's curated ledger
agrees byte for byte after extracting the original scope anchors.
The native producer ran in 7.10 seconds and the auditor in 6.54
seconds, each about 98 MiB. Both strict E008 TRAIN passes close.
No raw transcription, grammar, protected data, images or external
material entered.

The overlapping sample fixes the physical groups, target lines and
recorded spellings against the donor change. It does not extend to
all of E1963's targets or identify the reason for a locus's strict
admission. A result below the family maximum leaves capacity open
for the specified rate and does not validate an independent writing
law. This is a controlled measurement effect within TRAIN.
No language or meaning is identified.

[Protocol](../experiments/E1965_NESTED_DONOR_CEILING_PROTOCOL.md) |
Closure
