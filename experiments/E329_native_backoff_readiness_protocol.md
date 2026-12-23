_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E329: metadata-only native development readiness

Freeze before computing eligibility counts. No token text, image, prediction,
loss, fit or corpus parsing. This readiness check precedes any E329native scoring
and is separate from artificial E328arithmetic. It may run while E327audits.

Inputs only: original folio_split/E005folds, E262v2 documentary exclusions,
LR021/022/023documentary exposure ledgers. Exclusion union includes every literal
listed group, LR022banner groups/compound f85_f86, and **all** members of
and mark compound groups ineligible if any constituent is excluded. No new split,
fold reassignment, public-text exception or favorable folio selection.

Metadata-only readiness gate: at least five eligible original TRAINphysical
groups and all five original E005development folds represented by at least one
such group. This is necessary, not sufficient, for the proposed matched native
comparison. If any fold is empty, do not fit or score the registered five-fold
question. Preserve failure; a different question requires a separately justified
registration rather than silently weakening the gate. Witness/token support
would need a further frozen readiness check even if this metadata gate passes.

Predictions: (1) exact union, compound exclusion, original split/fold preservation
and all three synthetic range/compound/missing-fold fixtures agree independently;
(2) metadata readiness gate passes; (3) operational producer<=60s/peak256MiB,
independent math<=60s plus prior retention. Negative readiness is a useful result.

Save everymetadata group's original split/fold/exclusion reasons and eligible
fold support; no aggregate text statistics, protected/VAL/test/CAL/FINAL reading,
translation/key/sound hypothesis or model repair. Independent oracle uses direct
integer range expansion and constituent membership, not producer helpers.
CPU, <1MBoutput, closed storageguard, plain-language report, seal/localcommit.
