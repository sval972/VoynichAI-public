_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2176. Interrupted spelling variants in a readable historical edition

## Plain-language question

The Voynich training result concerns spellings that differ by one
sign when a word of the same shape returns after a short break.
We can ask a limited version of this question in a text whose
spelling and expansions are documented. Does the recorded word
order contain more such pairs than shuffling its actual vocabulary
among same-length, same-role positions? Does applying its existing
width-preserving annotations change the result? This is a control
on interpretation. It cannot identify the historical source or
underlying language of the Voynich manuscript.

## Identity and paired intervention

once per independent phase, with SHA256
3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d.
It is the same aligned edition cited by E2083, Karl Gunnar
Johansson, Menota v0.9.9, CC BY-SA 4.0. Preserve original record
IDs, exact byte starts, page/line event paths, original exclusions
and literal Unicode codepoints. See the [history and scope
reconciliation](20261118_E2176_CANDIDATE_DECISION.md). Keep earlier
precise scopes closed. No manuscripts, raw editions, protected,
external or linked material enters.

Reproduce E2083's exact accepted and excluded cases and complete
historical line admission. Require at least four accepted words on
an admitted line and no excluded record there. Keep all archived
line ranks, including omitted lines. Omit the original first word
and use the identical E1711 original SECOND, INTERIOR and LAST
role callable. Preserve original page and role tape order. The
two readings use every same original slot. WRITTEN is the archived
written spelling. WIDTH_NEUTRAL modifies it only when the existing
documented marked expansion changes spelling without changing the
number of recorded codepoints. Keep other forms unchanged.
Check full original word/line/admission counts against E2083.

## Fixed comparison

Historical shape is exact codepoint width. At each consecutive
three-slot original page and role window, a qualifying return has
equal widths at its ends and a different middle width. Keep all
original windows in denominators. At qualifying returns score exact
equality and one distinct codepoint substitution separately. Give
the reference the complete recorded per-page, original role and
width inventories, separately for each representation. Conditional
on the fixed width path, the expected probability is the exact
fraction of ordered pairs of distinct occurrences with the event
in that cell. Duplicates retain multiplicity. The producer computes
integer spelling and one-hole counts and the auditor enumerates
distinct occurrence indices directly.

WRITTEN DISTINCT on ALL is primary. EXACT, WIDTH_NEUTRAL, the paired
residual shift, WITHIN_LINE and CROSS_LINE are companions. Preserve
the exact gains, losses and treated endpoint cases as well as
unconditional total rates. The width-preserving intervention can
alter the same-shape word inventory and the observed positions'
matches. The paired residual subtracts each fixed inventory
prediction before comparing the two actual spellings. A fixed
one-to-one sign relabeling at each width/position/role would
preserve the outcomes and inventory expectations. Ordinary
sequential language or context-dependent spelling can violate
one or both exchangeability and relabeling predictions.

## Frozen decision and resources

For ALL require 1,000 original windows and 400 returns in 40 page
events. An individual representation and event also requires
100 nondeterministic opportunities in 30 events. The paired
comparison requires 100 treated returns in 30 page events. For
each separate within or crossing companion use 600 original
windows, 200 returns in 25 page events and 60 informative or
treated returns in 18 page events. Use equal page-event weights,
2,000 frozen draws, every page deletion and .002 per original
window as the practical margin. Retain both signed directions,
equivalence, open results and insufficient support.

Use full invented positive and intervention-loss controls, the
actual E1711 role callable, both independent source/event paths
and output and scientific regression checks. Expected local CPU
under one minute, 220 seconds cooperative, 768 MiB working set
and 4 MiB uncompressed result per phase. Total package cap 16 MiB.
Checkpoint per archived page and preserve original failures.
No exact rerun after native failure. A historical positive would
show that this limited analogue occurs in readable writing.
Other outcomes give a boundary of that control. Neither shape
or inventory is assumed equivalent to Voynich q/y geometry.

Recheck group inference and source receipts with
`python -B -m results.E2176.preparation.verify_outputs`.
Use `--owned RUN_ID` to verify an existing rehearsal.
