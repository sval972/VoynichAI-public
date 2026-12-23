_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E342: exact conditional edit expected counts and one regularized EM update

Source-free mathematical qualification. No corpus, native examples, new draws,
language identification or E340 parameter rescue. LR028 reviewed joint-string
estimation, not this conditional law. E336/E340 fitted one minimum alignment
while scoring all paths including early STOP. Test a fundamentally different
fitting operator consistent with the qualified conditional distribution.

Law: previous observed string x is fixed. Interior action row COPY/DELETE/
SUBSTITUTE/INSERT/STOP; END row INSERT/STOP. INSERT and SUBSTITUTE have separate
positive alphabet distributions, equal-character substitution distinct from COPY.
STOP terminates at any input position and ignores its unconsumed suffix. For
observed target y, matching paths form an acyclic (input,output) grid. All words,
including empty output, have generated length and stopping. No input likelihood.

Compute exact forward and backward masses, and posterior expected labelled event
counts using forward*edge*backward/P(y|x). Recover input-consumption moments.
Every posterior has one STOP, emitted count len(y), consumed count <=len(x).
Independent reference enumerates all finite compatible labelled paths, includes
early STOP and sums path probability/count products; no producer imports.
Independent polynomial interpolation checks probability derivatives in simplex
directions against posterior score (sum expected counts*dtheta/theta).

One MAP-EM update normalizes expected counts plus fixed pseudo-counts: 1/2 for
each allowed action, 1/10 for each emission. These correspond to Dirichlet shape
1+pseudo-count, not posterior-mean estimation or unregularized ML. Objective is
sum log conditional probabilities + sum pseudo-count*log parameter. Avoid log
rounding by exactly comparing R=product P(y|x)^10 * product action(theta)^5 *
product emission(theta), before and after one update. Positive priors and fixed
background ensure positive parameters/support. This does not prove global optimum.

Also qualify a fixed once-per-whole-word mixture with edit weight1/4 (and endpoint
fixtures0/1). Proper artificial ending-background emits first char preferred by
last input char, stop1/2, preferred1/5*2=2/5 and other1/10; if no input first
a3/10,b1/5. Thereafter STOP1/2,a3/10,b1/5. Multiply edit path expectations by
posterior component responsibility, not by fixed edit weight or per-character
mixing. The background stays fixed; update only edit parameters, same exact MAP
objective with mixture word probabilities. No trained background or mixture weight.

Frozen toy alphabet ab; three explicit positive parameter profiles. Qualify all
previous words through length2 and targets through length3 (3*7*15=315cases).
Three profiles: UNIFORM; ASYMMETRIC; COPY_HEAVY. Positive exact fractions in spec.
Six tiny paired datasets, preserved duplicates/empty pairs/repeated characters/
tail deletion and unseen emissions, with modes EDIT_ONLY and FIXED_MIXTURE.
One update per profile/dataset/mode, 36updates. Endpoint mode checks are fixtures.
No repeated fitting/parameter grid/outcome-dependent expansion.

Predictions/gates: (1) every forward probability and expected event count equals
enumeration; (2) all conservation/positive/simplex/mass identities hold;
(3) exact directional derivatives agree on the fixed derivative cases;
(4) all36 regularized objective ratios >=1, at least one strict increase in each
mode; (5) fixed mixture responsibilities and weighted sufficient statistics agree,
all scientific correctness fixtures pass. All five required for qualification.
Failure stops adoption, preserved without postoutcome repair under same version.

Resource limits: local CPU, producer<=120s, independent<=600s arithmetic plus
prior-integrity checks, <=100MiB results; cap100000 enumerated paths/case, 100000
grid cells, exact integer serialization. Typed limits retain checkpoint and fail,
no redraw or truncation. Immutable code/spec/fixtures/input and audit frozen before
outcomes. Guardv4/physicalfaultSTOP. Report plain language, qualified arithmetic
implementation, multi-iteration resources and new controls need separate protocols.
