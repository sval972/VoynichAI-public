# E1137 — Recurrence conditional on each line's local spelling composition

31 October 2026 cycle8block3. Prospective before new sampler or native counts.
Single parameter-free conditional reference, not a fitted/free text generator.

## Question and mathematical law

Reuse original682ZL/1575IT derivedTRAIN lines, originalgroups/folds/identities,
witnesses separate. Original line is glyphs interspersed by its actual spaces.
Supply its first glyph and exact multiset of (context-of-two,next-unit) events
from initial context (<START>,firstglyph), through all remaining glyphs/spaces,
including final EOS. Form vertices as context pairs and individually labelled
edges in original event order, edge emits next unit and moves to (last,next).
The EOS-ending context is a unique outdegree-zero root. Start is original
(<START>,firstglyph). All degree counts and initial context remain fixed.

Reference draws uniformly over DISTINCT strings obtainable by open Euler trails
using every event exactly once. All per-line glyph inventories, total length,
wordcounts, initial glyph and order2 event counts remain exact. Nonempty words,
no doubled/trailing spaces and >=3 eligibility follow from original events.
Individual wordlengths, complete words, their order and original G are NOTgiven.
This can be conditioned from any independent per-line order2 process with
strictly positive rows; arbitrary local rows cancel within each class. Given
the sufficient statistics, no fitted probabilities or group glyph table needed.
Across-line independence given those statistics is an explicit assumption.

Uniformity: directed Wilson loop-erased walks choose outgoing labelled edges
uniformly to form a tree toward EOS root. Every rooted labelled tree has equal
weight because product(1/outdegree(v)) does not depend on chosen tree. For each
nonroot vertex, fix its chosen tree edge last and uniformly permute remaining
outgoing labelled edges. Follow those lists from the fixed start. Each tree has
the same product factorial(outdegree−1) arrangements, yielding uniform labelled
trails. Every distinct string has the same product factorial(parallel multiplicity)
label lifts, hence strings uniform. Root has no outgoing edges. Self loops and
parallel edges retained, never merged/dropped. This is established algorithmic
method (bounded uShuffle review), not a historical writing proposal.

Exact typeclass size N = det(out-Laplacian minor at root) times product_v!=root
(outdegree(v)−1)! divided by product_(u,v) multiplicity(u,v)!. Exclude self loops
from Laplacian diagonal as well as offdiagonal; retain them in degrees/factorials.
Compute exact integer Bareiss determinant, no floating determinant/clamping.
All N>=1 integer, no conditional density dependent on the generated string:
log probability = −log(N), labelled normalizers recorded separately.

## Frozen support and scientific correctness

Before random cohorts or C scores, construct four deterministic valid trails
per line from TWO shortest-root-distance last-exit trees: choose earliest or
latest original edge among edges strictly decreasing distance. Each tree uses
nonlast outgoing edge order forward or reverse. Original word multiset plus
these four witnesses yield a conservative bag-mobility flag (>=2distinct bags).
Require >=100bag-mobile lines in >=10physicalgroups in EACHview. Every line,
including N=1/immobile groups, remains in evaluation if gate passes. Gate failure
=>UNASSESSABLE_SUPPORT, native random cohorts ABSENT, no threshold/order/extra
deterministic-witness rescue. This gate certifies available freedom, not power.
No effect score or model-selection use of those four witnesses.

Before first native: exact tiny-string enumeration, all labelled tree/edge-list
plans giving identical per-string multiplicities; empty/invalid/disconnected/
self-loop/parallel/open endpoint cases; exact Bareiss versus independent rational
or modular determinant/count; direct local probability identity; RNGseed replay
via independent data structures; count/glyph/transition conservation and positive/
negative collision fixtures. No parameter/context/wordcache fitting or grid.

Sourcefree same-size cost qualification:2257plans on fixed invented45symbol
lines (including determinant/support) and4000randomdraws; forecast1.5*(plan_time
+draw_time*88023/4000), <=750s and <=128MiB forecast. Fail parks nativev1ABSENT,
no native pilot or faster implementation rescue. Code freeze after all tests
and before native. Hard900s per production/audit,128MiB new outputs.

## Sampling, outcomes and audit

39complete cohorts per view, five original folds/source_indexorder. Python
random.Random seed1137000+1000000*vi+1000*fold+rep (vi0ZL/1IT,rep0..38).
Vertex order first occurrence when constructing graph, root retained. Wilson
starts at every nonroot vertex in that order. Each step randrange(degree), even
degree1. Forward pointer overwrite/then tree-mark traversal. Max100000Wilson
steps/line, max4096events; failure retains original partial and stops scope,
no redraw, seed/cap/order/source/tolerance change. Fisher-Yates for nonlast edges
from length−1 down1 using rng.randrange(i+1); even identity results retained.
Output edge IDs, tree edge IDs, steps, full string and exact N, terminal RNGstate.
Checkpoint each cohort/fold (390total), retain all39cohorts/allgroupcases.

Primary E1126C with SAME opportunities/42ZL44ITmulti-linegroups, singleton1each
Cundefined retained. Observed and all generated group's words/glyphs/lines/
all_pairs exactly equal. Same fixed39envelopes and observed-minus-median .001
rule: above97.5% plus margin=>UNDER; symmetric=>OVER; elseNOT_FLAGGED_BY_THIS_CHECK.
Same direction bothviews=>SAME_DIRECTION_MISMATCH_direction, else no such mismatch.
Report every flag, all cohorts/groups, descriptiveR; no alternate endpoint rescue.
Not flagged means limited conditional compatibility, not acceptance/equivalence.
UNDER would constrain these independent line-local laws under the supplied
statistics; not rule out every local, correlated, copying or linguistic process.

Auditor independently reconstructs graph/triplet counters; CRT determinants
using provably prime integer moduli and product>twice degree-product tree bound,
factorial class formula and valid conservation. Replay Wilson using explicit
loop-erased paths (not producer overwritten successor pointers), independent
Fisher-Yates and Euler traversal. Every random string/tree/edge/RNGstate and
all collision/cohort/flag arithmetic checked. Original CONT row products provide
same-probability check <=1e−9nats for every generated line. Shared old source
definitions/libraries and mathematical theorem remain, not independent data.

## Sources, completion and continuation

Only sealed derivedTRAIN E1122/E1124 originals/models and E1126observed records,
E1136 completed report/manifest for premise, reviewed normalized method payload.
No E1135VALinput/featuredesign, raw/image/STA/FINAL/providerTEST/protected reads.
No new retrieval in native work. The one method article scope is CLOSED.
No old E102decoder/source reopening; E1129reset, E1133cache, E1134ordinal closed.
LocalCPU expected<3min production/<4minaudit; notify cap/storage/checkpoint before
long stages, no retry on observation timeout. No installs/GPU/cloud/publication/
push/contact/reset/redemption/wait/schedule. After verification/report/records/
state/session/localcommit, continue nextjustified research whileallowanceremains.
