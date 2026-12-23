_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E643: exact letter-length support qualifies on all artificial cases

## Plain-language explanation

**Question.** If we are told how many symbols each underlying letter produces,
can we test consistent mappings reliably without guessing the cut positions?

**Approach.** Cut each candidate word according to the supplied lengths. Keep
the assignment only when repeated letters and symbol ownership agree. Test
every length combination in small artificial examples, then larger examples
matching the project's alphabet and letter-inventory sizes.

**Findings.** All 71,568 questions agree with independent checks: 58,549 possible
and 13,019 impossible. There are no unfinished cases. The audit covers 1,499,520
full-key comparisons and 58 correctness fixtures. Exact completion counts and
explicit full keys are valid. Some length profiles fail even though their
broader model can fit; those conclusions stay separate.

**Limits.** The lengths are supplied oracle information. We do not know them for
Voynich. This stage reads no manuscript or real-control text and establishes no
language, intended key, physical glyph or translation. Counts of fitting keys
are not probabilities or evidence for a unique reading.

**Next.** Compare a blind search with a length-informed search on newly generated
known controls with several expanded letters. The assisted test will diagnose
which information helps computation; it will not be presented as a decoder
that already has that information for the manuscript.

## Exact scope and checks

All 8,696 original E598models retain their alphabets and literal observations.
Each has eight supplied three-unit length vectors, giving 69,568 questions.
Every one of their 120/1,320 full injective keys belongs to exactly one vector.
The independent literal audit checks deterministic cut boundaries, support
indices, whole-profile feasibility, explicit padding and both cylinder counts.
The union of profile outcomes agrees with the unrestricted full-key family.
Another 2,000 seed643cases cover inventories23/26/27/37 and alphabets59/242,
with planted positives or forced contradictory values of one dictionary word.

For Aatoms and n1/n2units assigned lengths1/2, a profile needs n1<=A,n2<=A².
Exactly8,316profile failures are capacity-specific. They never reject a broad
parent. Under a partial key with s1/s2bindings, the exact profile cylinder is
P(A-s1,n1-s1)*P(A²-s2,n2-s2). The unrestricted parent count remains
P(D-s,M-s). Both are ordinary counts, not uniquely-decodable counts or message
probabilities. No reduced alphabet is used. The unchanged E627CSP receives
complete exact-profile rows; rows of a different length are invalid inputs.

Producer body 29.902300seconds; independent audit 48.679802
seconds, descriptive only. The audit imports neither compiler nor producer and
reads scale truth only after output freeze. All58fixtures and both terminal
storage guards pass. Resource caps remain explicit; no native profile search
or enumeration of all native length vectors is authorized by this result.

No new corpus/protected/image exposure, normalization, witness/source change,

Sources: [protocol](../experiments/E643_EXACT_LENGTH_SUPPORT_QUALIFICATION_PROTOCOL.md),
independent audit,
[qualification summary](../results/E643/v1/summary.json).
