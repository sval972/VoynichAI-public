_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E930 — Can a continuity objective create the proposed joining feature?

20October2026 America/Chicago. Register before implementation/enumeration.

## Evidence question and scope

E926's already-read background describes unary labeling and a continuity penalty.
Its possible joining effect remains INFERENCE, not an observed historical-image
artifact. E912 invalidated endpoint-only uncertainty bounds for a local upper-
bar/branch feature. Before such outputs could serve as physical-stroke evidence,
test the specific assumption that a unary-plus-continuity objective preserves
absence of that feature. This minimal model is deliberately specified here;
it is NOT the full published HBA, an implementation of Laplacian/Canny estimation,
a reproduction of the paper's results or a claim about its particular outputs.

Owned binary inputs only. No URL/page retrieval, source-body or source-image
read, metadata query, dataset, model, nativeTRAIN/VAL/FINAL, protected external
row, tuning/calibration or historical error-rate estimation. Source-history
retrieval rule is inapplicable. Prior source windows/tails/failed scopes stay
closed. E912 previously feature-qualified all3x3shapes: reuse is disclosed, not
independent data. New evidence concerns an exact energy and all of its optima.
E708's named-capability requirement is met by this topology-preservation check;
do not default to larger grids or generic key-fitting controls afterward.

## Frozen owned model and predictions

3x3 mask, row-major bit(y*3+x), foreground1/background0. Latent mask365:

    1 0 1
    1 0 1
    1 0 1

For every pixel, correct-label unary cost0 and wrong-label cost100, EXCEPT
top-middle(y0,x1), whose incorrect foreground label costs1. Define

    E_c(M) = sum_p D_p(M_p) + c * number of unordered
             four-neighbor pixel pairs having different labels.

Exactly c=0,1,2 in this order. No diagonal/periodic edges, scaling, padding,
edge-detector exceptions, threshold, fitted parameter or probabilistic truth
interpretation. All integers exact. Costs are stipulated artificial observations,
not derived from real pixels. Latent mask is known by construction, not annotation
estimated from an output. Source/sink orientation: foreground is source side;
source->pixel capacity D_p(0), pixel->sink D_p(1), two directed arcs of capacity c
for each unordered four-neighbor pair. A cut pays c once per differing pair.

For each c enumerate ALL masks0..511 in ascending order. Retain every exact
unary sum, boundary count, total energy, global4foreground component partition,
and E912local feature score/complete graph. Use old E912_connector.measure and
E912_connector_reference.measure UNCHANGED, depth2/connectivity4 only. The feature
is a maximal horizontal run length>=3, with >=2separate full-depth branches in
the immediately lower local rectangle. It is neither a letter count nor global
stroke ownership; global components are a separate diagnostic.

Retain ALL minimizers, without choosing one by tie-breaking. Predictions:

|c|minimum energy|complete minimizer set|feature scores|global components|
|--|--|--|--|--|
|0|0|[365]|[0]|[2]|
|1|6|[365,367]|[0,1]|[2,1]|
|2|11|[367]|[1]|[1]|

Mask367 changes only top-middle to1. Direct original energies[0,6,12], bridge
energies[1,6,11]; retain both exact masks and feature graphs. PrimaryTrue ONLY if
the complete three-condition table and optimum sets satisfy these predictions,
including the c1tie and c2unique one-pixel bridge. Complete contrary results
False; missing/failed required stage None/P0PARTIAL, no actual rerun or repair.
Agreement and prediction support are separate claims. This conditional finite
counterexample would refute universal preservation of feature absence for THIS
model, not establish prevalence or a real-image/script/H012/language result.

## Independent implementation and correctness gates

A: direct per-pixel unary and unordered right/down neighbor sums; foreground
flood-fill. B: separate bit decoding, explicit directed-capacity cut evaluation
for EVERY mask; union-find global components. Import separate immutable E912
feature implementations, never producer interpretation into reference. Separate
summary reconstruction verifies all minima/ties/direct witnesses. B also runs
exact integer Edmonds-Karp maxflow/mincut per condition, checks capacity bounds,
flow conservation, residual reachability, cut capacity, flow value and equality
to exhaustive minimum. One residual cut is not substituted for the complete
optimum set; all-optima enumeration stays authoritative for ties.

Before actual3x3 energy enumeration: qualify on owned1x1/1x2/2x2models, known
zero/one-label/tie/isolated/bottleneck/parallel-path directed networks, exact
all-cuts maxflow-mincut checks, asymmetric unary costs, pairwise factor and
source/sink orientation, shared-cost and c0ties. Knownpositive/negative/refusal
cases must test the entire final audit writer and strict reread with fresh
bars/one bridge/merged branches, but do NOT evaluate actual3x3 energy before
freeze. No post-outcome parameter or hypothesis change.

Strict integers (bool refused), dimensions1..3/max9cells, rectangular nonnegative
two-cost arrays, weights ordered unique integers0..2, no malformed/duplicatekey/
nonfinite input. Qualify corruption refusals for energies, order, missing rows,
feature graphs, partitions, minimizers, flow certificates, role/hash and output
remaining scientific stages, preserve available bytes/partial final and reap
children. Explicit serialization/double-key refusal/fullwrite-strictreread gates
avoid the old E917final-assembly defect; its original final remains ABSENT.

Freeze exact inputs/code/qualified outputs/selected runtime fingerprints;
registration and release local commits, completed freeze guard and terminal
standard library only, sequential A then B, each20s kill/wait. Controller/final
60s, output paths exclusive; failed required original stage not backfilled or
OS and runtime limit independence; no independent human semantic review claimed.

## Resource, reporting and preservation

CPU only, expected seconds, RAM<64MiB, scope64MiB including code/fixtures/all
1536rows/receipts/indexarchives/sealreserve, project-local TEMP/cache. No install,
GPU, download, cloud/provisioning requirement or external action. Before any
unexpected long run notify with revised bounds and checkpoint plan.

Plain-language report: question, approach, findings, limits and next step.
Preserve raw sources/checksums/witnesses/uncertainty/failed results/splits/
exposure logs/closed holdouts/LFS/old-to-new map. No push/publish/contact/reset.
No language, key, sound, meaning, historical transmission or decipherment is
established. GoalACTIVE toward user-authorized replenished about1% allowance,
with finish/checkpoint reserve; scientific outcome does not complete that goal.
