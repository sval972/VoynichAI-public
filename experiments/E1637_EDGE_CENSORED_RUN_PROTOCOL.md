_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1637 — Exact bound with right-edge censoring of a literal run

## Scope and competing explanations

Use exactly E1621's strict E008 TRAIN cohorts, both separate
transcriptions and full-tail exact shared lines. Keep every
maximal i/e run with its exact literal count and source identity.
Omit actual first words under the original projection. Add the
number of observed literal signs after each run in the same word.
Use the pinned E008 derived gzip JSON Lines archive once per
phase. No previous result payload, raw text, images, protected

The first model fixes one continuation probability for each run.
It may vary arbitrarily between runs. An arbitrary truncation
process can shorten a run whenever it ends with at most k
recorded signs following it in the word. The process can depend
on the realized latent count and surrounding context. The rival
allows age-dependent continuation or preselected durations.
Other explanations also remain possible. All recorded starts
are included once and remain the target population. The test
does not give the model missing or extra starts, insertions,
overcounts or shortening of runs outside the declared zone.

## Sharp finite envelope

Let S2 and S3 be observed survival at two and three signs.
Let C1 and C2 be the fractions with exact counts one and two
inside the censoring zone. Each supported physical group gets
equal weight. The same calculation with pooled weights is
descriptive. The fixed continuation mixture requires latent
S3 >= latent S2 squared. For fixed increase x in S2, lift
censored doubles to three or more and give every lifted single
at least three. This maximizes latent S3 at S3+C2+x, with
0 <= x <= C1. The smallest possible discrepancy is
(S2+x)^2-S3-C2-x, at x=clamp(1/2-S2,0,C1).
All unlifted singles stay at one. The envelope relaxes finite
event indivisibility, so a positive gap excludes discrete
extensions too. This result is sharp for the first two moments
of a continuous completion. When the gap is nonpositive a
mixture with p=0 and p=S3_latent/S2_latent matches those moments
in the closed parameter space [0,1]. Include the degenerate
zero case. The boundary p=1 is allowed as a limiting case.
This feasibility result does not fit higher moments or certify
an actual word-cap mechanism.

## Frozen decision

Report k=0 (word edge), k=1 (one trailing sign allowed),
and k=2 (two trailing signs allowed). Nested sets make the
last passing k a conservative description of supported scope.
For each sign and k use E1621's support (200 runs and 20 groups
per full view, 120 and 15 for shared). Compare the exact
balanced gap with .03 and its lower descriptive group-resample
endpoint with 1e-10 in all three cohorts. Use 2,000 matched draws
with seed 1637000+10*view index+sign index, resampling the same
physical groups for all three allowances. Preserve the
unweighted-pooled gaps and original finite counts separately.
No primary distinction if a cohort lacks support or misses
either margin. Report whether nonpasses have a positive
point gap, or feasible first moments under the allowance.
No threshold, source, cohort or wider-allowance rescue.

Check exact discrete endpoint or vertex minimization against
independent formulation on invented cases. Check constructive
feasible moments and an internal-obstruction control, inclusive
boundary and exact shared identity, resampling, support refusal,
actual gzip framing and complete audit candidate retention.
Under 30 s each expected. Hard caps 180 s, 512 MiB, 4 MiB
progress and 16 MiB final. Preserve failure and retire unused
passes. No retry. No historical alphabet or reading inference.
