# E1212 — Does the immediately preceding line carry a word preference?

Cycle 29 block 2. Freeze before any new input pass. See the
[decision packet](20261104_CYCLE29_BOUNDARY_DONOR_DECISION.md).

E1211 leaves the spatial scope of exact recurrence open. E1153 compared
resetting the glyph context at the first glyph of a new line with carrying
the last glyph of the previous line. E1190 varied leaf-wide spelling
profiles across the same conservative line links. This comparison instead
tests complete terminal word identity at a target after the supplied first
word. E1134's aligned-interior scope and E1189's disjoint allocation scope
remain closed. No copy weight or fit is selected.

## Geometry gate

Use the exact respective E1190 readiness outputs for E1153's audited TRAIN
links and the E1198 rows for E1182 admitted identities. Project only identity,
role and predecessor for the gate. Check same witness, locus, page, group,
fold and source index at the join. Use each triple of consecutive admitted
lines in one eligible chain, overlapping where available. Never bridge
an excluded line, page, gap or absent link. Preserve original exclusions.
Freeze a practical minimum of 80 triples across 15 physical groups per
witness. This ensures a minimum spread for a group-based comparison and
cannot guarantee power for rare word matches. Both witnesses must pass
before opening the E1165 frames or E1193 models. On failure report
`UNASSESSABLE_GEOMETRY`, keep all identities, and retire those unopened passes.

## Score and decision

For each triple, the first tail word on its last line is the target. The
terminal words on the immediately previous and two-back lines are NEAR and
FAR. Use grouped spellings and stopping exactly as in E1210. The target
has the same already paid initial context for each donor, the last grouped
glyph of the supplied first word. Compute both BASE probabilities from the
off-fold E1193/E1198 model. Compute observed-minus-BASE for each donor and
use the difference, NEAR minus FAR, as the primary residual. When donors
are equal, their contrast is exactly zero. Keep those and every other
eligible triple in the denominator. There is one contrast per target and
no count-likelihood or free-generation claim.

RESET with this spelling law has expected zero contrast. A mixture that
replaces BASE with the immediate terminal word on a nonzero fraction of
eligible trials gives a positive expected residual when the donors differ.
A mixture that selects either donor equally instead leaves a residual
proportional only to the negative BASE probability difference. A positive
result can constrain which line supplies exact repeat probability, while
other context errors or topical dependence may also explain it.

Use equal physical group means among eligible groups and 2,000 paired
draws per view, seeds 1212000 and 1212001. `NEAR_ADVANTAGE` requires mean
above .01 and lower bound above zero in both witnesses. `FAR_ADVANTAGE`
requires mean below −.01 and upper bound below zero in both. `EQUIVALENT`
requires both full ranges within ±.01. Otherwise `UNRESOLVED`. Report
separate observed and predicted totals, equal donors and every group and
signed contrast. A null or uncertain result gives no affirmative evidence
of proximal carry. No rate search or fallback window.

## Passes and checks

One pass per named file and phase on the E1190 readiness and E1198 numeric
outputs. If both views pass, one pass per exact E1165 TRAIN frame and
respective E1193 numeric output per phase. Frame and readiness history
lookups missed the index. Reconcile exact identities and previous
exposures through E1182/E1190/E1198/E1210 and their receipts. No raw source,
protected data, external material, E1153 payloads or old runner opens.
Verify all E1198/E1165 admitted identities and event hashes for each scored
triple member. Verify fold exclusion. Audit geometry by an independent
successor walk and spelling probabilities by direct event factors. Check
chain gaps, same-target contrasts, equal donors, and reference arithmetic
on invented data. Expected local execution under one minute per phase and
16 MiB output. Caps 600 seconds and 128 MiB. Keep original failures and
retire unused passes.
