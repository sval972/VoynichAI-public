# E1911 - Which sharing rule predicts complete held divisions?

## Decision

E1910 shows LINE and GROUP can match repeated words, unfamiliar
forms and counts at the same weight when given unspaced lines.
Its complete partition scores favor LINE at the weight chosen
for point calibration. Does the lead survive when groups that
set the weight are separate from groups that test it? A single
rule for a whole group predicts that division patterns stay
coherent across lines. Drawing independently on each line
allows them to vary. They make identical one-line predictions
at the same fitted weight, while the complete-group forecast
and exact repetition moments can differ. E1528 uses a related
comparison on different conditional spelling-profile laws with
the word count supplied. This study retains hidden cuts and
counts and explicitly tests all three inventory constraints.

## Fit and input roles

Use one producer and one auditor pass on exact E008 derived
TRAIN. The exact hash history returns UNKNOWN. Reconcile with
E008, E1528/E1893 and E1900/E1906/E1908–10. Keep the original
strict lines, literal symbols, physical groups and held folds.
Maintain separate ZL and IT component fits. Earlier exact
passes remain closed. Raw material, protected data, images
and historical sources remain outside the study. No retry.

For each fold, fit the unchanged E1908 BEFORE and SPELL
laws on the other physical groups. Separately in each witness
take up to three training lines per group by the smallest
hashes of the fixed E1911 namespace and locus identity.
Retain all eligible groups. The estimator chooses one shared
probability of BEFORE for both witnesses at this fold. Maximize
the exact mean complete partition log probability of the
line-wise mixture over [0,1], weighting the witnesses equally,
their physical groups equally, and normalizing within each
group by recorded word count. Use the concave derivative
with 52 bisections and endpoints as admissible optima. Exact
flatness picks .5. Freeze fit-only rosters and the weight in
the local progress journal before scoring any held line in
that fold. Fit components again deterministically from the
same groups to limit memory. Neither true counts nor cuts from
the held groups enter the weight or component fitting.

The group forecasters both use that same weight. LINE takes
the mixture separately for each held line and multiplies its
probabilities. GROUP takes the mixture once over the product
of all lines. Both give the same marginal probability to an
individual line. BEFORE and SPELL alone serve as references.
Only the ordered unspaced letters are furnished to these
held forecasts. Use E1910's exact cross-law moment calculation
with each original group's out-of-fold weight. Verify the
component score and marginal ledgers against the published
E1910 numerical data at closure. That result supplies no
inputs to this study.

## Frozen evaluation

Support is 25 training groups per witness per fold to learn
the weight, plus E1910's held support. The primary score is
the complete held-group log probability per recorded word,
giving groups equal weight. A winning model must beat
the other mixture and both single laws by .025 bits per
word at the point and every single-group deletion, with
positive intervals in both views. Use 2,000 fixed group
resamples seeded from 1911000 plus fixed offsets.

A joint outcome also requires the independently learned
mixture to match count, novelty and recurrence in both
transcriptions. Use the E1908 margins of .25 words per
line, .03 novelty and one repeat per 1,000 opportunities,
with the point, deletions and entire group interval inside
each margin. Use the same group weighting and 2,000 fixed
resamples starting at 1911500. Report SCORE_ONLY if the
forecast criteria pass but joint calibration misses. Report
separate calibration results for both mixtures and OPEN
or UNASSESSABLE where appropriate. The physical manuscript,
meaning and unconditioned language production remain open.

Qualify the weight optimizer at its interior and endpoints,
the nested line/group probability math, independent forward
and backward normalizers, and both full-size invented phases.
Expect at most four minutes per phase and under 4 MiB of
results. Hard caps 300 seconds and 512 MiB. Preserve progress
by fold and original failures. Local CPU only.
