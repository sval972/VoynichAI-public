# E627: exact fully-bound row bitset optimization

Source-free qualification only, no native solve. E618 currently scans every
compatible row to find the first whose units are all assigned. Replace this
with compatible & complement(union of unit-incidence masks for unassigned
units), then select the same least set bit. Keep row order, branch order,
input validation, original capacities, search state and resource bounds.
Old source remains immutable; literal derivation receipt records exact edit.

Prediction: same status, witness, negative certificate, node and state counts
for all69,792 E618 qualification cases; zero completed disagreement. All
small-key oracle families remain those already independently frozen in E618.
Recheck fresh outputs with existing source-free exhaustive/independent-cylinder
oracles in a separate audit. Five new fixtures include6,144 exhaustive small
incidence queries,100 five-thousand-row/37unit masks, noncontiguous unit IDs,
censors and original capacity; run existing14 E618 fixtures too.

600s producer/audit,100MB artifacts; no per-case cap change: use
E618's registered30s/100knodes/states. Checkpoint batches, stop between cases
on cache/E627_STOP_AFTER_CURRENT_CASE. Any mismatch halts before native use;
no timed speedup or new native inference from this qualification. Preserve
code/results/failures, plain-language report, guarded local CPU, seal/commit.
No vocabulary/code-bound/corpus/protected exposure, Azure/GPU, publication or
contact. A later same-input native/control comparison is separately registered.
