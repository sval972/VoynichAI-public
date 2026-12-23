# E2173. Exact local spelling inventories at interrupted returns

## Question

The fitted fresh law underpredicts exact and one-symbol returns
in E2170 and E2172. A different explanation is that nearby lines
share a vocabulary and exchangeably distribute its spellings
among slots of identical shape. Holding their actual inventories
fixed makes this explanation testable. The exchangeable law
predicts zero average residual at the recorded shape path. A
process that puts related spellings unusually close can exceed
that reference even when it is supplied the complete inventory.
This conditional test does not forecast an unseen page vocabulary.

## Data, strata and conditional reference

Use one strict E008 derived TRAIN pass per independent phase.
Archive results/E008/v1/converted_loci.jsonl.gz, SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
Reconcile [the literal lookup and authored history](20261118_E2173_CANDIDATE_DECISION.md).
Retain the original page, role, source order and each original
transcription, with its own 5,000/12,676 slots. No alternate
line splicing, new transcription policy or fitted role. No raw
or protected data, images, other sources or earlier source reuse.

For each literal page, sort the admitted intact lines by their
recorded source starts. Start a new disjoint block at indices
0, 4, 8 and so on, including a shorter final block. The size
four uses a previously documented geometric grouping. Fix the
origin before access. Condition on the complete observed shape
path, where shape means typed width and initial q and final y
flags. Maintain exact spelling multiplicities within each fixed
role and exact shape separately for PAGE, BLOCK4 and LINE. A
line has its own word inventory even if this makes some
comparisons deterministic. The phases do not refit language,
word weights, word families or any copying rate.

When x and z are the first and third slots on an original
same-role tape with the same shape, include an event if the
intervening slot has a different shape. Preserve all original
triple positions as rate denominator, including nonreturns.
EXACT is restored spelling and DISTINCT changes exactly one
typed symbol. Expected probability at two different cells is
the number of qualifying pairs divided by the product of cell
sizes. At one cell, use ordered pairs of distinct occurrences
and divide by N(N−1). Duplicates remain distinct occurrences.
Conditioning on the middle shape fixes eligibility and leaves
the comparison pair's spelling inventory intact. The producer
uses integer spelling and masked-sign counts and the auditor
enumerates pairs of occurrence indices directly. Both preserve
deterministic cells, individual probabilities, original
scope counts and same-block versus crossing-block indicator.

## Supports and decisions

Primary BLOCK4 DISTINCT uses every ALL window. EXACT, PAGE
and LINE are defined companions. WITHIN_LINE takes all three
slots on one literal line. CROSS_LINE is its complement.
Do not promote a companion to primary after accessing results.
In ALL, require 1,000 windows, 150 return events in 20 physical
groups and 40 informative events in 12 groups per outcome and
reference scope. An event is informative when its exact
conditional probability lies strictly between zero and one.
In the within and crossing panels use 400 windows, 65 returns
in 12 groups, and 20 informative events in eight groups. Keep
complete inventories and signed means regardless of support.

Use equal-weight physical groups, all deletions, 2,000 fixed
group draws and the inherited 0.002 per original window margin.
Both BLOCK4 DISTINCT results positive gives excess beyond this
local stock. Both equivalent establish the prespecified bound,
with PAGE positive in both views recorded separately. All other
open and unassessable outcomes remain distinct. Keep original
return and event counts frozen as reconstruction checks from
E2170/E2172. The empirical inventories are supplied outcomes.
No historical precedence, source independence or linguistic
meaning follows from the result.

Use local CPU with a checkpoint per physical group, 240 seconds
cooperative, 768 MiB memory, up to 8 MiB uncompressed result per
phase and 32 MiB across the package. Expected native analysis
under one minute total. Record incomplete receipts and retire
remaining precise passes on failure. Source-free and emitted
result checks are completed before opening the native scope.

Verify the emitted receipts and group inference with
`python -B -m results.E2173.preparation.verify_outputs`.
Use `--owned RUN_ID` to recheck an existing rehearsal.
