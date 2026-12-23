# E2088 — Cross stop and next-sign context at fixed widths

## Laws and information supplied

One exact E008 derived TRAIN pass per phase. Use
E2086's original typed noninitial target positions,
roles, physical folds and full held word scores.
Do not give any law the true target width, spelling,
familiarity, previous word, or group-specific held
distributions. For each role, factor E2086's order-one
and order-two transition row into the probability
h of stopping and next-sign distribution conditional
on continuing. Fit both using the same frozen source
counts and existing two-sign smoothing.

Use four complete spelling laws. ORDER1 applies
order one to both parts, STOP2 to the stop part
only from order two, CHOICE2 to the next-sign
choice only from order two, and ORDER2 to both.
Every crossed transition has probabilities h for
stop and (1-h) times the selected normalized sign
distribution otherwise. Give all four the original
start law. For each candidate full word condition
its raw probability on its own width using an exact
finite-state sum, and then multiply by the proper
common CAL_CLOCK mass of that width. These laws are
normalized over all nonempty words. CAL_CLOCK also
appears as a reference using the unchanged E2086 law.
The actual target length is withheld throughout
prediction. Audit E2086 endpoints using the direct
existing bigram and trigram calculations.

## Decision and calibration

Compare ORDER2 minus STOP2 (choice context with
stop context present) and ORDER2 minus CHOICE2
(stop context with choice context present). Both
positive in both witnesses means both make a
distinct incremental contribution. A positive
component with the other equivalent under the
same .02-bit margin establishes dominance of
that component in these laws. All other patterns
remain mixed, open or unassessable; preserve every
positive, equivalent, negative and missing panel.
Report each hybrid against ORDER1 and each other,
the original ORDER2 versus ORDER1 and CAL_CLOCK,
and realized unfamiliar comparisons. No extra
outcome is substituted for the primary decision.

Use identical E2086 margins, equal-group pairing,
2,000 paired physical-group resamples, all group
deletions and same support gates. Report unfamiliar
mass and independent repeat gaps for each complete
law under E2086's .05 and .005 margins. Preserve
each typed witness separately. Aggregate exact
same-role repeat positions on original literal
pages and never use prior words for forecasting.
Numerical guard 10^−9. Seeds 2088000 plus 1000
per witness, 100 per endpoint and model offsets
in declared contrast order. Rounded earlier
authored endpoint means serve as a verification
reference. There is no need to read old result
bodies.

## Verification and stopping

Qualify small-alphabet enumeration for both
crosses, separate planted stop-only and choice-only
advantages, and complete full-size invented phases
with supports. Check independent stratum stopping
DPs and both original spelling endpoints. Verify
new numerical results, journals and frozen group
identity. Cap each local CPU phase at 240 s,
768 MiB, 1 MiB progress and 8 MiB decoded output.
Preserve original partials and retire unopened
passes on actual failure. No retry, protected
payload or older result body, raw, image or outside
access. This factorization changes probabilities
under stated typed units and roles, without locating
a physical boundary or providing language evidence.
