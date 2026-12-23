# E2184. Exact adjacent shape inventories and interrupted returns

## Observable and comparison

At every consecutive three-slot window in the original
within-page E1711 role tape, score one if the first and
third typed width, opening-q and final-y shape agree
and differ from the middle. Preserve all original slots,
original role and distinct literal page and physical group
identities. The eligible input is one independent producer
and one independent auditor pass on exact strict derived
TRAIN `results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
No other source payload, raw source, alternative word
boundary policy, single-witness replacement or protected
access. [Prior scope check](20261118_E2184_CANDIDATE_DECISION.md).

For each distinct middle shape b on one role tape, fix
the prefix through its first visit, the suffix from its
last visit, and all complete labeled passages from one b
to the next b. A passage may be the single b-to-b link.
Rearrange only the order of the complete passages.
The first and last tape states and every directed shape
pair multiplicity stay exactly fixed. For a stationary
first-order shape law within a role and page, conditional
on these inputs, every allowed passage assignment has
equal probability. The identity assignment always exists.
Labeled duplicates do not change the permutation weighting
because their multiplicities are the same for each
compatible sequence.

The event count at this b spans all interior joins plus
from the prefix and into the suffix when those supply two
neighbors. For each join compute its exact probability
from the neighboring ends of the relevant passage pools.
If both are in the same pool, draw two distinct labeled
passages in order. Different pools draw independently.
Prefix and suffix endpoints remain fixed. Count outcomes
where the outer shapes agree and both differ from b.
The independent auditor enumerates all allowed labeled
pairs for each join. At each b, the expected number
sums over visits, even when the rearrangement moves a
particular visit to a different original index. The
separate conditional orbits for different b may overlap.
Their expected count discrepancies add by linearity.
No claim of independent join draws or a joint shuffle
over all shapes follows.

ALL is primary and lets complete passages of any length
change position. GEOMETRY restricts exchanges to exactly
equal lists of source indexed word pairs and same-line
versus crossing-line indicators at every link within the
passage, preserving the original slot index pattern and
line-crossing flags. It also preserves the directed shape
pair counts separately at every supplied indexed edge type.
The resulting conditional null can depend on those supplied
edge types. The exchanges can change each literal line's
shape inventory. Its separate
GEOMETRY_WITHIN_LINE companion uses the original joins
with both neighboring links within one line. Neither
companion can rescue ALL.

## Outcome and finite limits

Equal physical-group means per original window, paired
with 2,000 fixed group resamples and every physical-group
deletion. Material margin .002 per original window.
Support minima (original windows, nondegenerate joins,
informative physical groups) are (1000, 100, 20) for ALL,
(1000, 40, 14) for GEOMETRY and (400, 25, 10) for the
within-line companion. Ensure ALL denominators 4,514 and
12,121, original shape returns 315 and 936, and within-line
denominators 2,368 and 6,533. Require direction or
equivalence separately in both primary witness records.
Persist mixed/insufficient outcomes and every group count.

A common excess or depletion conflicts with the simple
first-order model's conditional mean. A stable higher-order
law, position effects, slowly changing local preferences,
and transcription effects are possible explanations of
a discrepancy. Diagnose the supplied geometry separately.
This test never forecasts an unsupplied spelling, a full
layout or a meaning. Correlated adaptive TRAIN witnesses
and fixed-reference group inference limit generalization.

Qualify producer and auditor against complete enumeration
of three-label tapes of lengths 3–6, affirm exact transition
multiplicity preservation in every legal reconstruction,
qualify both full invented original roles and the audit
finalizer, verify emitted support and inference separately,
and run the 84 shared regressions. Local expected under
two minutes. Cooperative cap 240 seconds and 768 MiB per
phase, 8 MiB decoded output per phase, 32 MiB total.
Checkpoint each physical group. Preserve unsuccessful
original phases and never reuse or retry their closed
passes. Verify emitted files with
`python -B -m results.E2184.preparation.verify_outputs`.
