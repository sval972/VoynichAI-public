# E2155. Causal exact recall and fresh-profile ceiling for known variants

## Question and exact scope

Can exact recall from an admitted page prefix,
with an arbitrary choice between E2154's fitted
fresh spelling profiles, account for otherwise
unavailable one-sign relatives of the latest same-role
anchor? Use the real recorded target and order,
leaving its spelling, width, identity in fitting stock
and annotation unknown at prediction.

Use one producer and one auditor pass each on exact
strict E008 `results/E008/v1/converted_loci.jsonl.gz`,
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`,
and derived E1142 TRAIN `results/E1142/v1/metadata_frame.json`,
SHA256 `ffda77b23b38d7e12283004325f73e49f9bec8b07fb2493285919c8a215ad0a0`.
Retain original physical-group folds, separate views,
exact annotation joins, 5,000/12,676 scored noninitial
slots and all current admission rules. First words are
donor-only and never add scored targets. Preserve every
input identity and prior exposure.

E008 history |
E1142 history.
Reconcile E1142/E1143, E1554, E1588, E1723, E1978,
E2096, E2101, E2104 and E2153/E2154. E1554 concerns
out-of-fitting-stock innovations with a different
anchor, comparison family and original admissions.
Neither old pass reopens, nor any old numeric
result body, raw, image, protected or outside source.

## Candidate and donor definitions

On each separate view, keep the original order by
literal page, stored source line start and recorded
token ordinal. Maintain the latest earlier noninitial
word of the same role on that literal page as anchor.
Require the anchor to be fitting-known and to have
at least one distinct fitting-known one-codepoint
substitution of identical typed width, q-prefix
flag and y-suffix flag, using E2096's exact neighbor
enumeration. This is the complete starting V(u).
Maintain a separate donor inventory at every slot,
from all earlier retained words on the same literal
page, including first words and any role.

The main ALTERNATE_DONORS donor inventory additionally
allows either literal reading of a matched locus.
For a completed earlier matched line, add all words
in the alternate recording, even if it has a different
word count. In the current line include only preceding
alternate ordinals, and only when both whole-line
word counts agree. Include the alternate first word
under the same current-line rule. No future slot or
other page is a donor. Other-view-only loci with no
base-line match remain excluded and counted.
Keep the base anchor and target unchanged in all
comparisons. NATIVE_DONORS retains the same native
prefix and omits alternate donors. The two donor
inventories yield two available-complement sets
V(u) minus the respective observed prefix. Retain
all admitted anchor trials with empty sets as exact
zeros and report nonempty breadth separately.

## Upper probability with arbitrary state and donor choice

Reuse E2154's exact fit, both profile word contributions
A_h(w), and state masses through width 48. For the
finite unavailable set E, any exact causal donor recall
from the admitted prefix has probability zero of landing
in E. A fresh draw from profile h gives at most
sum_{w in E} A_h(w) / in_cap_h. This also allows any
allocation of the remaining overflow event, since
the complete profile probability is at least in_cap_h.
Take the maximum across the two complete profiles.
This bounds any convex policy choosing arbitrary
fresh states and exact earlier donors using all admitted
past context. The bound does not require stationary
state coupling, a fixed recall weight or a fitted rate.
A newly edited earlier word is outside exact recall.
An unrecorded, external or earlier off-page donor
is outside the defined inventory.

Both states must pass the same fit admissions as
E2154 in every fold and role. Retain state masses,
upper bounds and independent complete word rates
for the exact same finite unavailable event.
In a separate fixed companion replay the unfiltered
known substitution cohort from E2154 and its nominal
mixed-state upper rates. It checks the original roster
and arithmetic and supplies no failed-primary rescue.

## Decisions and verification

Each bounded panel needs at least 1,000 retained
anchor trials in 20 groups, including at least
500 nonempty candidate sets in 20 groups. Keep
actual supported counts and all exclusions. Use
equal-group rate residuals (observed indicator
minus upper probability), .005 point and deletion
margin, 2,000 paired group draws. Seeds 2155000
plus 1,000 per view, 100 per panel, and 0 upper
or 1 independent. Score ALTERNATE_DONORS first,
NATIVE_DONORS second and the unfiltered replay third.
Both ALTERNATE_DONORS upper residuals POSITIVE
reject the declared family. Both negative or
equivalent gives NO_REGISTERED_UPPER_EXCESS,
with unassessable, open and mixed outcomes distinct.
Coarsened word probability, arithmetic agreement
and robust conditional excess establish no known
language, historical copying or decipherment.

Qualify exact allowed history updates, all-role and
first-word donor removal, aligned alternate prefixes
and unmatched lengths, no future-word choice,
finite mass and mixed-profile upper bounds, both
full invented paths and 84 targeted regressions.
Use local CPU, 240 seconds and 768 MiB per phase,
max 8 MiB encoded result and 1 MiB progress.
Checkpoint per fit and group. Preserve failures
and retire unopened native phases after an actual
failure. Close all exact passes, with no rerun.
