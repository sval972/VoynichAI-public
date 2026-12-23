# E1943 - Can within-word midpoint statistics account for the y/q gap cue?

## Decision

E1109 finds more q beginnings after y endings than an
exchangeable whole-base control predicts. E1449 leaves
two fixed coupling strengths unresolved on a different
novel-base panel. E1906 shows that signs on both sides of
gaps predict the observed cuts. E1936/E1941 show that
an internal splice law explains the aggregate exact
repeat rate with enough position and inventory conditions
supplied. E1942 nearly co-calibrates pairs and triples.
The new question is whether this kind of within-word law
can also predict a cue across genuine recorded gaps.

The null law does not use a neighboring word. It still
has the exact internal composition of the page and can
preserve the overall rates of both signs. If the actual
joint rate remains higher even with every slot's midpoint
signs supplied, the discrepancy constrains a new
observable beyond the repeat rates. A match would show
that the corresponding within-word conditional law can
account for this particular joint rate. It would not
contradict the different conditioning in E1109.

## Exact source and estimands

One producer and one auditor pass on the bound E008
strict EVA TRAIN archive. Literal hash history UNKNOWN,
reconciled with E008, E1109, E1906, E1932 and E1936.
Both separate witnesses, all 682/1575 lines and all
observed internal gaps stay. No raw, images, outside
sources, protected, alternate witness or exact prior
phase. The q/y distinction is a preselected typed EVA
indicator. Do not alter it under grouped spellings.
Retain every original before/after opportunity, including
one-sign forms. The observed totals should reproduce
E1109's 728/1600 q-after-y cases out of 5000/12676
gaps. Report verified checks before interpretation.

In HEAD_FIXED, the beginning of the following word is
unchanged and the previous word's ending can move.
In TAIL_FIXED, its ending is unchanged and the following
beginning can move. Use the published midpoint split.
Condition on literal page, width, first/interior/last role,
two half inventories and all fixed half placements. Compare
STOCK and BRIDGE_COUNTS from E1936 and SLOT_BRIDGE from
E1932, which additionally preserves the exact two midpoint
signs at every position. Compute probability of the
movable y or q directly from the uniform fragment stock.
For BRIDGE_COUNTS it is the mixture over the allowed join
labels with masses from the actual local joint midpoint
table. Either orientation preserves the total number of
each word-edge sign across eligible gaps in each literal
page, because every preceding role and following role
takes part uniformly and no word crosses role or width.
Verify both marginals exactly for every law and page.
Only their joint placement is evaluated.

## Frozen gates and decisions

In each witness/orientation require at least 100 genuinely
movable-endpoint junctions across at least 20 physical
groups in the strongest SLOT_BRIDGE law, with the opposite
flag present and both candidate endpoint values possible.
The support gate is checked before any signed effect.
The primary includes every gap, with equal physical-
group weights. Fixed sparse and one-sign cases contribute.

Use observed minus exact expected y/q joint rate per
thousand gaps. Same law and orientation comparisons at
2,000 paired group draws and seeds 1943000 plus 100 per
literal witness (ZL,IT), 10 per orientation and 1 per
law. Joint positive residual requires more than +5 at
means and all deletions plus a positive interval in both
views/directions using SLOT_BRIDGE. Joint equivalence
requires every point, deletion and interval within ±5.
Report whether BRIDGE_COUNTS also meets this equivalence
rule, and keep STOCK as a baseline. Otherwise the overall
comparison is open. Estimates concern these exact
conditioning events, and no confirmed physical shape,
sequential history, phoneme, language or reading follows.

## Qualification and limits

Check exact 2x2 marginal conservation, q-only and y-only
positions, source replay guards, both orientations and
complete invented inputs. Compare analytic expectations
with finite small permutations independently. Native
CPU expected below one minute per phase, hard cap 300
seconds, 512 MiB and 4 MiB per phase. Checkpoint group
geometry and outputs. Preserve failure, retired passes
and original source identities. No retry.
