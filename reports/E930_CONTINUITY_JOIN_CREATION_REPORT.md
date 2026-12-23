_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E930 — A continuity objective can create the measured joining feature

20October2026 America/Chicago (actual UTC21October). CLOSED.
P0PASS_SCOPED_PROVENANCE/P1EXACT_MODEL_PREDICTIONS_MATCH/predictionTrue.
One owned finite mathematical model; no physical source or native writing test.

## Plain-language explanation

**Question.** Could an image-cleaning rule create the connected shape we would
later try to interpret as original pen strokes?

**Approach.** We constructed two separate vertical strokes in a tiny black-and-
white grid. A known artificial observation favors the correct color of every
pixel. A second rule penalizes neighboring pixels with different colors. We
checked every possible output at three fixed strengths of that second rule,
keeping ALL equally good answers. Two separately implemented calculations and
an exact graph-cut check verified the results. The old joining detector was
used unchanged, with its original limitations.

**Finding.** With no continuity penalty, the original two strokes are the unique
best answer. At the middle strength, both the original and a version with a
one-pixel upper bridge are equally good. At the strongest registered strength,
the bridged version is uniquely best. The bridge creates the upper-bar/two-
branch feature despite its absence from the known constructed input.

**Why it matters toward decipherment.** Optimizing a binary image can create
exactly a shape we might otherwise count as a feature of the writing system.
For this specified model, preservation of feature absence is false. E926's
general concern now has a finite mechanism counterexample. This does not show
that the full published binarizer, a historical photograph or Voynich has this
artifact. A processed output cannot alone validate its own physical strokes.

**Limitations.** Costs and latent strokes are artificial, not learned from
photos or calibrated uncertainty probabilities. This is not the full HBA,
Laplacian/Canny implementation or a reproduction of published performance.
No real-image effect size, period comparability, script identity, letters or
meaning was measured. The local feature ignores outside connections and can
their agreement is not an independent human or physical documentary witness.
The same3x3shapes were previously feature-qualified in E912; reuse is disclosed.

**Next step.** Do not enlarge this artificial grid or tune a continuity weight
for native material. A real joining comparison needs a declared source-bound
control with independent ink/writing-region evidence and explicit uncertainty,
scale, ruling, damage and comparison roles. Review remaining documentary and
parallel-control options against completed scopes before registering another
source; retain NOT_READY if these requirements cannot be supported. E929's DOI
route and all old source budgets remain closed. A known physical control could
qualify a measurement; it would still not supply a Voynich translation.

## Fixed objective and exact results

Row-major latent mask365 and bridge367:

```text
original     bridge
1 0 1        1 1 1
1 0 1        1 0 1
1 0 1        1 0 1
```

Correct labels cost0; wrong labels cost100 except top-middle wrong foreground
cost1. Energy = summed unary costs + c*unordered4-neighbor disagreements.
No diagonal/periodic edges or edge-detector suppression. Original unary0,
six disagreements; bridge unary1, five disagreements. Only top-middle changes.

|c|original energy|bridge energy|global minimum|ALL minimizers|feature scores|
|--|--|--|--|--|--|
|0|0|1|0|365|0|
|1|6|6|6|365,367|0,1|
|2|12|11|11|367|1|

All512masks for each c checked,1536complete rows retained per implementation.
No chosen tie-breaker. Original foreground components[[0,3,6],[2,5,8]];
bridge has[[0,1,2,3,5,6,8]]. The E912local bridge graph is
[[0,0,3,[[3,6],[5,8]]]], score1, versus original empty candidate graph/score0.
The two separate lower local components do not imply two physical letters;
global foreground connectivity and local rectangle branches are distinct.
Direct rows/masks/graphs are retained, not only summary hashes.

## Independent calculations and scientific correctness

A sums unary terms and right/down pair differences, flood-fills foreground,
and calls unchanged E912run-scan/flood-fill local feature. B decodes bits by
division, evaluates directed network cuts, union-finds foreground and calls
unchanged E912interval/union-find feature. Both complete row tables and all
minimizer summaries agree. Auditor freshly reconstructs B's full table; this
extra computation is disclosed, not a third independent interpretation.

Foreground is source side: source->pixel D(background), pixel->sink
D(foreground), both directed neighbor arcs capacityc. Exact integer Edmonds-
Karp flow per condition equals the exhaustive minimum. Capacity/nonnegative
residual/skew flow/conservation/residual reachability/cut-value/model-network
binding checked. A residual cut is one optimum, never the whole tie set.

Before actual3x3energy enumeration: seven hand-known1x1/1x2/2x2models check
asymmetric costs, orientation, zero ties, pairwise factor and checkerboard
minima;19invalid-model cases; three direct feature-only3x3fixtures;16flow
controls including all cuts in12owned directed networks, zero/direct/bottleneck/
parallel cases;24audit corruptions; four strictJSON and one outer-duplicate-key
refusal. Type-sensitive canonical comparisons refuse Boolean/float energy
substitutions. Seven fresh positive full-final entries, one negative expected
result, two contract/strict-source refusals and six real failed/missing/deadline
output/actor execution. Additional outer-controller full-final success and
failure/missing/deadline controls qualify the60s owned controller boundary.
All qualification firstexecution/unchangedcriteria; positive controls prevent
always-refuse. Entire final serialization, exclusive write and strict reread
tested before actual; E917original missing final never repaired.

return0/ended/no timeout; actor commands/PIDparents/stdio hashes/source-before-
after/complete output and all finalbindings verified. Worker20s/controller60s
limits. Original entire final write/strict reread once, guarded total
2.994s. Requiredguards0/noevent/stop.
Registratione925914a4/release
d5cd9c6d5, completed release
guard/terminalpermit before actual. Freeze332paths/
4selected runtime identities, not entire OS/stdlib.
FinalSHA256 c855b3a9950654cbdae30c33179f873f4a23723b63d27bb7e47c57e593a329e6.

## Preservation and scientific meaning

230closed scopes/17originalP0partials/E901separate complete technical nonpass.
E929original DOI error-only/null, prior date roles unresolved; E927ancillary
SyntaxError archive/guard1 preserved/not18thoriginalP0partial; E917originalfinal
ABSENT; old missing originals/source tails/source budgets remain. E912endpoint
shortcut INVALID remains; E930adds a distinct conditional model counterexample,
not native uncertainty calibration or a historical-image measurement. H012on
real writing UNTESTED. No change to native47TRAIN/28VAL/26FINAL, exclusions or
protected external rows. No native feature/statistics/training/model/label use.
Raw/checksums/separate witnesses/uncertainty/frozen failures/splits/exposure logs/
LFS/commit map preserved. Everyartifact/TEMP/cache local/CPUonly/no download/
pending reading intents. GoalACTIVEtoward authorized replenished around1%,
finish/checkpointreserve. Structural fit is not translation; no language,
key, sound, meaning, historical transmission or decipherment established.

Protocol experiments/E930_CONTINUITY_JOIN_CREATION_PROTOCOL.md.
Final results/E930/v1/independent_audit.json.
Direct witness data/metadata/E930_direct_witness.json.
Exposure data/metadata/E930_exposure_log.json.
