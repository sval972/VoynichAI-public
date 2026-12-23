# E2166. Shape memory on both sides of a recorded line break

## Registered scope

Use strict E008 derived TRAIN only, one producer and one auditor
read of `results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Retain all 5,000/12,676 original noninitial word slots,
original roles, physical groups, literal pages and both
witnesses. Reconcile source history
with E1931, E2080, E2092, E2093, E2159, E2160 and E2165.
Every earlier exact read stays closed. No fitted input, prior
result payload, protected, raw, image, historical or external
source access. The bounded history index misses this archive
and does not establish independence.

## Matched actual geometry and different predictions

Order by the original source line start and slot index on the
literal page. Keep each original role separately; counted steps
are only among slots of that role. For any central anchor with
three earlier and three later same-role words, require that
exactly one of its nearest neighbors has the same original line
locus. On that same side the third neighbor must still have the
anchor's line locus. The third neighbor on the crossing side
must have a different locus. Admit both directions; do not
choose on the similarity of any word. Retain the same anchors
and all four targets for the comparisons at one and at three.
A crossing can go farther than the first different line;
preserve a companion holding both across-line targets on one
literal line. Line labels are recorded geometry, not evidence
about exact distance in the ink or writing chronology.

Primary shape is typed length, opening q and terminal y.
For lag k record the indicator of that shape on the same
line minus the indicator on the crossing side, both relative
to the original central word. Report NEAR at k=1, FAR at k=3
and DROP=NEAR−FAR. Apply the same summaries to typed width
alone and exact spelling as companions. Separate the left-
inside and right-inside cases as layout companions.

A stationary local retain-or-redraw process with a fixed page
shape distribution, and a stable exchangeable page preference,
have equal conditional probabilities at the two sides of the
anchor. Fixed mixtures of those laws with the same behavior at
line edges still give a zero difference. This prediction uses
stationarity and the reversible scalar transition, with no
fitted strength.

If local retention stops at each original line break while the
same stable page distribution remains, the difference at lag
k is `(1−D_page(anchor_shape))*s^k` for fixed D_page and
local rate s. It is nonnegative and contracts with distance.
If each line instead has an independent stable Dirichlet shape
preference around the same fixed page law, the difference is
`(1−D_page(anchor_shape))*d_line` at either lag. Both shapes
retain the same overall marginal. Qualify exact finite pair
laws, reverse exchange of directions and opposite full-size
invented timing examples. These are restricted models;
ordinal effects, heterogeneous line roles and other changes
in real page contents can also separate the two sides.

## Decision and verification

Equal weight for physical groups within separate ZL and IT.
Use 2,000 group resamples and all single-group deletions.
Practical margin .005 for the three contrasts. Each primary
endpoint requires 500 anchors in 20 groups, 40 variable
anchors in 12 groups. For NEAR or FAR, variable means a nonzero contrast.
For DROP, require one of its two constituent contrasts to
be nonzero on the same four indicators. Layout companions require 200/15
and 24/10 respectively. Keep all event counts and effect
support. No promotion of a companion to the primary decision.

A positive joint NEAR and DROP, with neither FAR negative
nor unassessable, supports the contracting pattern.
Positive NEAR and FAR with equivalent DROP in both views is
compatible with sustained line preferences. Near, far and
drop equivalence in both supports the small-effect pattern.
Retain positive NEAR with unresolved timing, OPEN_OR_MIXED,
and primary unassessable judgments separately. A pattern
compatible with one restricted prediction cannot identify
the physical writing process. The fixed comparisons use
adaptively reused related TRAIN transcriptions.

Seeds 2166000 plus 1,000 per view, 100 per panel in ALL,
LEFT_INSIDE, RIGHT_INSIDE, ONE_OTHER_LINE order, plus
10 per metric in SHAPE, WIDTH, EXACT order, and 0–2 for
NEAR, FAR, DROP. Local 240 seconds/768 MiB, 8 MiB result
and 1 MiB group progress per phase. No rerun or backfill.
Retain original failed bytes, both independent full paths,
and 84 scientific regressions. Consumed scopes close and
unused scopes retire after a native failure.
