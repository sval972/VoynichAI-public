# E948 — Certify extrema of component counts under binary pixel uncertainty

21 October 2026. Register before implementation or exhaustive run. SOURCE FREE.

## Plain-language question and decision

If a fixed region has definitely-ink pixels L and possibly-ink pixels U, can we
certify its smallest and largest possible number of connected pieces over every
completion L subset K subset U? E912 showed that endpoints do not bound its local
joining-candidate count. E552 measures fixed-seed connection cost and cannot prove
pigment truth; E930 shows an optimization can create a connection. This experiment
qualifies a different, precisely named uncertainty calculation. It neither repairs
those results nor changes their feature/region/adjacency or physical meaning.

The main finite universe is the SAME3x3 size as E930, not a larger-grid rescue:
all3^9=19683 ordered L/U intervals; all512 binary masks. Gridgraph four-neighbor
edge-only connectivity, no wrapping/padding. Exterior is excluded explicitly.
No photographs, fonts, sources, native/external corpus, model fitting, language,
OCR, threshold/crop/rescaling, new acquisition or protected content is used.
Source-history lookup does not apply because there is no retrieval/page reading.

Prior review: E912/E552/E930 reports and H012; E022/E023/E188 already cover nearby
similarity and conditioned repetition, so do not rerun their negative tests with
a new score. E179's count cache discards order; that observation alone does not
justify another generic proximity test. E050/E655 use other graph constraints;
no algorithmic novelty is claimed. Existing Markdown keyword review found no
previous uncertain-component-extrema experiment; not exhaustive novelty proof.
E946/E947 historical source routes stay closed. Native physical inputs remain
NOT_READY; a mathematical PASS supplies neither calibrated L/U nor letter truth.

## Prespecified formulas and proof obligations

C(K)=number of nonempty connected components. Empty mask has0. Let H be possibly
ink vertices outside L AND outside all four-neighbors of L. Formulas to verify:

    minimum C(K) = number of U-components intersecting L.
    maximum C(K) = C(L) + maximum-independent-set size in induced graph H.

Minimum witness: union of exactly those U-components intersecting L (empty if
Lempty). Lower certificate: different U-components cannot connect within K and
each containing mandatory pixels must contribute at least one component.

Maximum witness: L plus independent optional vertices I in H. Upper reasoning:
components containing L contribute at most C(L); every other component admits
one representative in H, and representatives from different components are
nonadjacent. Thus their number is bounded by independence in H. For FOURneighbor
grid H, construct bipartite matching M and a vertex cover Vc with equal sizes.
Validate disjoint matching edges, every graph edge covered, I=H minus Vc and
|I|=|H|-|M|. These explicit certificates prove the optimal size: every independent
set omits at least one endpoint of every disjoint matching edge. Do not rely on
an imported solver, an asserted theorem, or agreement alone. No claim that all
intermediate integer counts are attained; test extrema only.

Primary prediction: certificate-formula minima/maxima equal independently
enumerated extrema for ALL19683intervals, with admissible attaining witnesses.
The reference enumerates each L/U completion and uses a separate DSU component
routine, not producer matching/floodfill. Expected total completion visits4^9=
262144; count and verify. Producer enumerates base3 digits, reference loops U and
ascending subset L; compare canonical (L,U) keys without relying on enumeration
order. Independent certificate audit imports no producer mathematical kernel.
Every one of512 binary component counts compared independently before extrema.

Prespecified direct witnesses (predictions, not computed outcomes):
- L=0,U=511: minimum0/maximum5, K=341 attains5 versus endpointUcount1.
- L=16,U=511: minimum1/maximum5, K=341 attains5 versus both endpointcounts1.
- L=0,U=11, fixed3x3: four-neighbor maximum2 (K=10), eight-neighbor maximum1.
  The four-neighbor independent witness is NOT independent under eight-neighbor
  adjacency. The API REFUSES connectivity8; do not silently extend parity/matching
  certificates to diagonal edges. Reference directly enumerates this one tiny
  eight-neighbor witness only; no8neighbor sweep or tuning.

P0 provenance separate from P1EXACT_COMPONENT_EXTREMA_VERIFIED / CONTRADICTED /
NOT_READY_CONTRACT. Any interval/witness/certificate mismatch is failure, retained
without exclusions, tuning, new grid or post-result criteria. Contract refusal
None; required original actor missing/failed/deadline gives P0PARTIAL, original
final/outputs never rerun/backfilled. Complete disagreement is technical nonpass.
One mathematical run is not independent historical evidence or calibration.

## Qualification and execution contract

Register original main spec before code: width3,height3,connectivity4,ALL_INTERVALS.
Versioned strict JSON API permits width/height integers1..3 only, bool notinteger,
0<=L<=allbits,Uvalid,LsubsetU. Qualification may use1x1,1x2,2x2all81intervals and
explicit empty/full/forced/optional/border/disconnected/matching-invalid cases;
no main3x3 exhaustive output before freeze. Hand expected extrema, separate
bruteforce, renamed order, invalid masks/types/bounds and forbidden8neighbor
checks. Test forged cover/matching/witness certificates fail. Four fresh whole
driver final write/strict reread controls positive/negative/refusal/exception;
six real failure/missing/deadline controls covering BOTH actor positions plus
standalone success/strictJSON checks. A deliberately inconsistent owned expected
prediction must give complete P0PASS/P1CONTRADICTED/False, not always-refuse.

Separate producer matching/floodfill and reference DSU/completeenumeration in
fresh isolated no-site/no-bytecode local processes; original sourcehash before/
after, PIDparent/command/rawstdio/terminal receipts. Duplicate-refusing final
assembly/write/strict reread. Exact code/spec/qualified fixtures/runtime hashes,
localrelease commit/completedfreeze guard/terminalpermit before actual. Failed
editions preserved/newsubtrees only; no actual rerun or missing-original repair.

CPU only expected under2minutes, <=64MiB artifacts incl reports/seal/indexarchives.
Each mathworker60s kill/wait; controller180s. Notify before materially longer
machine-bound run, stop/checkpoint on deadline without expanding limits after
actual failure. No GPU/cloud/install. All artifacts/cache/TEMP/env in project;
existing outsideproject runtimes read-only. Plain-language report includes proof
scope, failure modes, exact finite universe, why neither L/U nor components imply
ink/letters/meaning, and physical-control prerequisite before any native use.

Preserve raw/checksums/witnesses/uncertainty/frozen failures/splits/exposurelogs/
holdouts/LFS/savedcommitmap; no native role change or model admission. Update state/
session/milestone and commit useful work locally. No push/publish/contact/cloud/
reset. GoalACTIVE toward1%remaining with finish/checkpoint reserve, latest41%.
Structural fit is not translation; no language/key/sound/meaning/decipherment.
