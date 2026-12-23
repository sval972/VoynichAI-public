# E2135 — Testing the documented parse against an equally compact alternative

Use exact E008 strict noninitial words, original role and five
physical folds per view. On fitting words only, take the original
fitting dictionary and full singleton fallback of E2089. Hold each
word's visible spelling, first and last group, total number of groups
and multiset of fragment widths. Use a finite search over residual
width counts to find every eligible path. The alternative selects one
minimizing the number of shared original interior boundaries, then
breaks ties lexicographically by the sorted original unit codes. A
unique path stays fixed. Compute occurrence counts and exact numbers
of paths even when the reassignment gate fails.

Require at least 100 actual reassigned fitting occurrences in at
least 15 physical groups in each view and fold. Decide this before
any held probabilities or effect estimates. No change of constraints
or threshold can compensate for inadequate support.

CANON uses the original E2089 two-group law, fitted on the source
parse. ALT uses the same model fitted on the alternative paths,
with only continued choices after two groups allowed to change.
Both use the canonical first chosen unit, transition row following
one emitted unit, and canonical stop probabilities. No held path,
actual category or word width enters the model as input. Marginalize
every grouping of the full visible word and use the original E2090
complete width and familiarity probabilities. Keep TYPED2 and
CAL_CLOCK at the same budget. Retain the raw and allocation components
of CANON minus ALT, the complete word forecasts and same-role exact
repeat and unfamiliar calibration.

Require supported CANON minus ALT gains on both FULL and UNFAMILIAR
in both views plus the same positive CANON over CAL_CLOCK for a
canonical advantage. Analogous negative evidence plus alternative
benchmark adequacy favors ALT. Four equivalent comparisons with both
passing the benchmark support practical sufficiency. Preserve a
separate reassignment-support status, ordinary insufficient support
and open/mixed outcomes. Maintain E2132's supports, equal group
weights, .02 bits, fixed-fit 2,000 draws and all-group-deletion
bounds. Seed 2135000 plus 1000 per view, 100 per panel, and listed
metric index. The independently fixed direction rules are unchanged
from the preselection. Earlier complete typed and canonical scores
are checked against authored E2133 results on supported routes.

Two strict E008 passes, one producer then auditor. Independently
qualify a forward DP and suffix enumeration, exact widths, restored
fixed edges, mixed ties, insufficient support and genuine altered
paths. Both invented phase launchers and all 84 regressions pass
before freeze. 240 s and 768 MiB per phase, 1 MiB progress and
8 MiB decoded output. Preserve original partials and retire any
unused passes after native failure. No protected, raw, image,
historical body or outside material. These are mathematical choices
among the documented transcription paths. Independent evidence is
needed to relate them to the writer's actual units.
