_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E948 — Exact connected-piece extrema certified under binary uncertainty

21 October 2026. CLOSED. P0PASS_SCOPED_PROVENANCE /
P1EXACT_COMPONENT_EXTREMA_VERIFIED / primary prediction True. SOURCE FREE.

## Plain-language explanation

**Question.** When some pixels are definitely ink and others only possibly ink,
can we calculate the smallest and largest possible number of connected pieces?

**Approach.** Fix a3x3pixel region and count connection only through shared edges.
One program constructs the extreme images and certificates proving that no better
extreme is possible. A separate program tries every allowed completion of every
uncertainty pattern. Neither program reads a photograph or manuscript.

**Finding.** The certified answers match complete enumeration in all19683
intervals, covering262144completion visits and512possible binary images. Simply
counting pieces in the two endpoint images is unsafe. For example, if only the
middle pixel is certain and all nine pixels are possible, both endpoint images
have one connected piece. This allowed completion has five:

    # . #
    . # .
    # . #

Under the fixed edge-only rule those five ink pixels do not touch. The exact
range for this interval has minimum1/maximum5. These are pieces of a synthetic
mask, not five letters, branches, penstrokes or observed manuscript signs.

**Limitations.** The calculation is conditional on the supplied region, adjacency
and definitely/possibly-ink masks. It does not tell us which photograph pixels
belong in those masks, distinguish pigment from stain, recover erased ink or
verify a region boundary. Diagonal connection changes answers: the fixed small
counterexample has four-neighbor maximum2 but eight-neighbor maximum1. The API
refuses eight-neighbor input. Software agreement and graph certificates do not
establish historical or physical truth. No native image or protected text enters.

**Why it matters toward decipherment.** Shape analysis should preserve uncertainty
instead of choosing convenient pixels. We now have an exact, qualified component
extrema calculation for this fixed problem. E912's different joining-candidate
count still lacks endpoint bounds, E552's seed costs still fail their all-example
margin, and E930's continuity artifact remains. This result does not repair those
features or qualify a real-script comparison. No language/key/sound/meaning exists.

**Next step.** Keep native physical analysis NOT_READY. Seek a separately registered
source-controlled TRAIN reference with explicit annotation, uncertainty and region
roles before any real-image use. Do not enlarge this grid, tune old thresholds or
silently replace the joining feature. Holdouts and closed source budgets remain.

## Exact finite universe and result

All3^9=19683 L/U intervals, LsubsetU, every LsubsetKsubsetU. Producer uses base3
0absent/1optional/2mandatory order; reference uses ascendingU thenL and submask
completion enumeration. Canonical(L,U) keys checked complete/unique, independent
of enumeration order. All512binary component counts independently match. Total
completion visits4^9=262144 checked, not a count of independent observations or
real-image samples. Reference retains extrema, one smallest attaining mask per
extreme and visitcounts; it does not retain a separate full completion ledger.

|Registered direct interval|Minimum|Maximum|Explicit witness|
|--|--:|--:|--|
|L0/U511|0|5|K341 attains5; Ucount1|
|L16/U511|1|5|K341 attains5; bothendpointcounts1|
|L0/U11, four-neighbor|0|2|K10 has2components|
|Same tiny interval, eight-neighbor check only|0|1|K10 has1component|

The last row is one fixed diagonal counterexample, not an eight-neighbor sweep,
algorithm qualification or physical adjacency choice. No performance extrapolation
to full photographs or claim that every intermediate integer is attainable.

## Why the bounds are certified

Let C(K) count nonempty components; C(empty)=0. Minimum equals the number of
U-components meeting L. Each such component contains mandatory ink and cannot
connect across distinct U-components. Including exactly their union attains this
lower bound. Optional U-components with no mandatory ink can be omitted.

For maximum, remove L and every four-neighbor of L from U, leaving graph H. Any
component containing mandatory ink contributes at most C(L) in total. Every other
component supplies one representative in H, and representatives from different
components are mutually nonadjacent. Hence maximum <= C(L)+independence(H).
Conversely L plus an independent set in H attains that count without merging any
mandatory component. Thus equality holds. This is a component-count argument,
not a claim about letters or E912's mask-dependent candidate rectangles.

The producer constructs a matching M and vertex cover Vc of equal sizes in the
four-neighbor bipartite grid, with I=HminusVc. Audit checks every matching edge,
disjoint endpoint, covered graph edge, independent pair, exact H, witness
admissibility/count and cardinality. Any independent set must omit at least one
endpoint of each disjoint matching edge, so |I|=|H|-|M| proves optimality. The
certificate argument is explicit; no imported optimizer or unverified assertion
of a theorem substitutes for it. This standard graph machinery is not novel.
Enumeration independently verifies both extrema, beyond algorithm agreement.

## Qualification, process and preservation

10hand extrema cases, 4
small exhaustive grids (at most2x2), six hand binary counts,
22invalid-input cases and
16forged-result/certificate refusals pass.
Reordered producer rows preserve audit. Five strictJSON/final-key refusals pass.
Four fresh complete-driver final write/strict reread entries cover positive,
deliberately wrong expected answer(False), refusal and explicitly caught OWNED
qualification exception. Exception injection is unavailable in actual mode.
Six real failure/missing/deadline controls cover BOTH mathactor positions,
preserve absent resultpaths and reap children. Standalone success and four outer
controls, including a positive wholefinal, pass. Main3x3 universe not run before
freeze; no post-result code, criterion or grid change, actual rerun or backfill.

Actual controller and both isolated no-site/no-bytecode mathworkers return0/
ended/no deadline. PIDparent/launch/command/rawstdio/sourcebefore-after/frozen
bindings checked; original whole final written/strict reread. Storageguard
11.075s/noevents-stop. Registration
adefc463d, release
36507fa78; completedfreeze/
terminalpermit before original actual. Selected runtime fingerprints are not a
physical evidence, historical reading or peer review.

248closedscopes/17originalP0partials, separate E901/E933 complete nonpasses. New
scope report/final/exposure authoritative; raw/checksums/separatewitnesses/
uncertainty/frozenresults/splits/exposurelogs/holdouts/LFS/savedcommitmap unchanged.
E945TEST and E942exposureaddendum/ancillaryhistorysearchnotice remain. No new
photograph, corpus, protected value, nativefeature/statistical report, model,
label, calibration or role admission. All artifacts/cache/TEMP/env projectlocal/
CPUonly/no install/GPU/cloud/push/publish/contact/reset. Allownedended/no pending
readingintent. GoalACTIVE towardabout1%allowance with finish/checkpoint reserve.
Structural fit is not translation; no language/cipherfamily/decipherment.

Protocol experiments/E948_EXACT_COMPONENT_INTERVAL_PROTOCOL.md.
Final results/E948/v1/independent_audit.json.
Exposure data/metadata/E948_exposure_log.json.
