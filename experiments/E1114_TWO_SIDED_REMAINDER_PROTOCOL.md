# E1114 — Does y/q survive two-sided spelling-remainder control?

Prospective26October2026; strict TRAIN only. No E1111VAL body, new source,
physical panel crop or original closed grid is reopened.

## Bounded decision and relevant prior work

One selected question: can the established association be explained entirely
by the spelling remainder of the preceding word paired with the following base?
E1109 controls only following exact stripped-q remainder/page/role. E1112's
productive full-word version fails; its weights/smoothing/seeds remain closed.
E1113 physical panel is unassessable, not a source of corrected corpus labels.

At most three candidates considered at this cycle boundary: (1) the selected
two-sided remainder control, which adds an explicit omitted spelling context;
(2) a new lag/line-state test, lower priority because E107/E1107/E1108/E1110
already constrain these versions and another lag/threshold would duplicate them;
(3) lexical recurrence/copying, lower priority absent a new mechanism beyond
E177–E188 page/line caches, E340/E346 and E996. No new review of entire program.
E713 preserves whole-word line inventories under reordering, but does not fix
each neighboring remainder pair; E109 establishes broad q/y prior art. No global
publication novelty claim. The statistical premise differs from earlier grids,
not merely a larger dictionary or different cutoff.

PAIR_CHOICE: within a page, target role and exact pair of spelling remainders,
q labels are exchangeable across preceding final-y/non-y slots after conditioning
on observed q and y totals. Remainders may affect pair choice arbitrarily.
EDGE_OR2: same conditioning but allocations weighted2^T, T=number y→q boundaries.
These are explicit conditional laws, not historical grammar/cipher families.
They disagree on relative weight of the possible allocations in variable strata.

Positive: OR2 beats exchangeable law and all-view conditional criterion passes,
constraining this pair-remainder explanation. Negative: OR2 likelihood ratio<=1
all views, deprioritizing this fixed edge law. Mixed => INCONCLUSIVE. Low support
=> UNASSESSABLE_SUPPORT, not no effect. No automatic coarsening of spelling,
removal of pages, weaker gate, smoothing fit or another odds value after outcome.

## Population and exact construction

Unchanged E030 strict native TRAIN ZL/IT, EVA/STA, E005 groups unchanged. All
noninitial targets in eligible lines; all four original views retained separately.
Target role SECOND/INTERIOR/LAST as E1109. Let L=previous unit word, R=target.
Define A=L[:-1], Y=(L[-1]==y); B=R[1:] if first R is q else R; Q=(R[0]==q).
EVA q/y and STA D1/A2 unchanged. Stratum=(page,A,B,target_role).
This holds the complete left spelling except its final unit, and complete right
spelling except one possible initial q, fixed simultaneously. It is not an
identified lexical or morphological base pair. A non-y final unit can differ
across rows and that uncertainty is explicit. Empty A from a one-unit L is a
valid distinct context, not missing. Empty B is counted/excluded exactly E1109.
Keep original full identities/words in TRAIN ledgers, not new physical labels.

Per stratum 2x2 counts: previous not-y/y by target not-q/q. Reuse E037 exact
fixed-margin hypergeometric convolution and E1109 measure/support/Holm functions
unchanged. No new native parameter fitting. Preserve original labels r/m and
interior/last only as documented mathematical cell names. All non-variable cells
and excluded empty-right counts stay in support and exposure logs.

## Readiness and endpoint

Same prospective E1109 minimum: at least50 variable occurrences,10variable
strata,5physical groups, in every view. Report complete group support/maxshare,
not just passing totals. Fail any => support outcome; do not compute effect
scores in that case. A sparse original population is not silently broadened.

If ready, exact convolved observedT, mean, excess, upper tail and normalized
OR2 likelihood ratio, plus all physical-group effects. Holm across4upper tails.
EDGE_OR2_SUPPORTED only if likelihood ratio>1 and adjusted upper<=.05 all4;
EDGE_OR2_NOT_SUPPORTED if ratios<=1 all4; otherwise INCONCLUSIVE. This criterion
is inherited for comparability, not a calibrated discovery p-value after TRAIN
reuse. Related views share evidence and different conditioning is not replication.

These are conditional allocation references with overlapping word boundaries.
Some abstract reallocations need not form a complete jointly consistent string:
do not promote a table law to a full writing mechanism. E1112 proper full-word
comparison and its negative result remain authoritative at their own scope.

## Qualification, execution, audit and closure

Register input/protocol identity before implementation and scoring. Reuse native
membership/unit mapper; qualify new context extraction with source-free tests:
different left remainders split a confounded positive pooled example, genuine
within-pair edge signal survives, empty-left/empty-right, exact role/page/group
isolation, EVA/STA and input-order invariance. Freeze code before source analysis.
Independent auditor rebuilds all occurrences/contexts from original TRAIN records,
checks every ledger/count/support gate, and if ready uses qualified independent
hypergeometric recurrence for all masses/ratios/tails/Holm/group outputs. No
production collector or measure imports in auditor. Shared source/unit mapping
assumptions disclosed; no independent paleography implied by software agreement.

Local CPU expected<30s per phase, cap600s and32MiB (compact gzip ledgers, no huge
pretty count snapshots). No network/install/GPU/cloud/contact/publication. Preserve
all failures/partials; don't restart after timeout. Plain-language report, seals,
records and useful local commit, then next justified action while allowance remains.
