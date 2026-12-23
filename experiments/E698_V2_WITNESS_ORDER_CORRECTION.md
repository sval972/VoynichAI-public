# E698 V2 — Preserve V1 and correct partial witness ordering

V1's frozen1024-case qualification failed at seed698case17, observedAAAAAAA,
synthetic trainingAA/BAAB. Only best_cut_witnesses differs; exact mass, maximum,
16-way tie count and64renderings match the independent oracle. Original code,
tests, freeze, failed guard/log and full diagnostic are preserved.

Partial cut lists cannot use ordinary lexicographic truncation: an empty list
sorts before [2], but after appending final7, [7] sorts AFTER [2,7]. To retain
the globally first two full witnesses, sort partial cuts with finaln appended
as a sentinel before truncating. Any future cut is later than every existing
cut, so this ranking is preserved under a shared future extension. Final cuts
still use ordinary lexicographic order. This changes witness display only,
not probability/count/branching/model or qualification inputs.

Create additive V2 module/tests/runner, keep V1 unchanged, add exactcase17
regression, freeze V2 code and rerun all1024originalcases/stresses and an
independent saved-output audit. No source/model tuning or actual source use.
