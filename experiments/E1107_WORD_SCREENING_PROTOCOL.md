# E1107 — Full-word screening of earlier boundary information

Registered prospectively 26 October 2026 after the candidate packet, before new
analysis code or manuscript scores. H002/H004 structural comparison; H006/H007
limits apply. No language/meaning inference or publication novelty claim.

## Question and rivals

For consecutive words A,B,C in one eligible line, does A's final unit predict
C's first unit after the complete B and ordinary boundary context are supplied?
This tests a new conditional separator, not E107's closed q/y tuning grid.
The executable rivals are the following fixed conditional categorical laws;
they are statistical production hypotheses, not historical reconstructions.

Use four configurations: strict ZL and IT, each EVA and existing STA units.
Use E030 native membership only, unchanged words/units/exclusions. Fit the five
original E005 TRAIN physical-group folds; evaluate each group only from the
other four folds. All triples i=2..n-1, no line/page/missing-word bridge. Record
original source row/locus/index and physical group. E030 contains eligible
TRAIN only; verify split/page membership before using any text field. Do not
read a full/raw corpus or protected text. No witness joining or uncertainty repair.

Let Y=first(C), X=last(A), E=last(B), W=the complete unit tuple B. Supplied
c=(min(3,len(B)),min(3,len(C)),role), where role is THIRD when i=2,
otherwise LAST when i=n-1, otherwise MIDDLE. THIRD takes precedence for
three-word lines. This matches the earlier coarse-context convention in spirit
but is fixed here explicitly. Lengths/roles are observed inputs, not predictions.

Fixed output alphabets: EVA `abcdefghijklmnopqrstuvxyz` (25 basic symbols);
STA = every unit in the respective E008 mapping inventory, obtained from the
existing E712 native STA preference alphabet. Verify input units are supported.
No evaluation-fitted alphabet. All models predict exactly the same Y on the
same rows and use alpha=1/2, hierarchy strength=20 without optimization.

Fit counts on fitting triples only. U is additive-half pooled Y. CTX(c) backs
off to U. EDGE(c,E) backs off to CTX. LEX(c,W) backs off to EDGE(c,last(W)).
STATE(c,W,X) backs off to LEX(c,W). REMOTE(c,E,X) backs off to EDGE(c,E).
Every row has p(y)=(N_y+20*p_backoff(y))/(N+20). Unseen rows use exactly their
backoff. All are normalized categorical laws; LEX is the local whole-word
rival, STATE the persistent-context rival, EDGE the compact boundary baseline.
REMOTE is one predeclared low-dimensional diagnostic, not a selected rescue.

## Frozen outcomes and decision

Primary: equal-physical-group mean log-loss gain LEX minus STATE, bits per
target initial. Transfer-support criterion: >0.01 bits in **all four views**,
and the 2.5% whole-group bootstrap bound >0 in each. Use 2,000 resamples,
random.Random(1107), independently per configuration; resample saved group
means, no refit. Report token-weighted gain and all folds/groups too. This is
adaptive TRAIN evidence; bootstrap ranges omit fitting/adaptive uncertainty,
are not fresh-confirmation intervals or calibrated probabilities of a mechanism.

Secondary: EDGE minus LEX under the same 0.01/all-four/positive-bound rule.
Report EDGE minus REMOTE descriptively to separate sparse lexical conditioning
from coarse incoming-context predictability. No extra pair, lag, word subset,
context order, strength, threshold, seed or layout feature after outcomes.
Expose all model losses, support counts (seen W, seen W+X), count-row/cell
complexity, all negative groups and exact fallback fractions. Finite supported
rows do not prove power; failure to improve does not prove independence.

Positive primary changes priority toward an explicit state mechanism and a
future distinctly grounded confirmation. Positive secondary alone constrains
the endpoint-only predictor but neither proves grammar nor a lexical meaning.
Negative primary closes this **fixed predictive hierarchy**, not all stateful
mechanisms; no within-study grid rescue. Arithmetic/source failure is
unassessable, not a scientific negative. A poor control result parks execution.

## Checks, provenance and finite resources

Before manuscript scoring, source-free tests: exact rational hierarchy and full
alphabet sums; unseen contexts; repeated symbols; no evaluation-count fitting;
whole-group separation; line barriers; local synthetic law with no remote gain;
persistent synthetic law with useful remote gain. Use a balanced, fixed authored
binary control, not a new harder decoder challenge. Independent audit rebuilds
contexts/counts from original archived rows, checks every target probability
by Fraction arithmetic without importing production analysis functions, verifies
group isolation and recomputes all group/aggregate endpoints and bootstrap bounds.

Hash protocol and input bindings at registration; hash module/runner/tests
before scoring; preserve model snapshots, row probabilities/identity/support,
summary, exposure receipt, terminal output, audit and manifest. Verify E030
archive/membership/split against E713's original bindings and freeze E005 folds.
No whole-history rehash needed. Source-free tests run base Python313 -B -Xutf8
with no bytecode and project-local TEMP/cache. CPU only, expected <2min/phase,
hard600s/phase and64MiB new output cap. Fresh output paths; preserve errors and
partials, no automatic cap extension/restart. No external source, holdout,
GPU/cloud, contact, publication, reset or installation. Useful local commit,
plain-language report and next scientific decision follow verification.
