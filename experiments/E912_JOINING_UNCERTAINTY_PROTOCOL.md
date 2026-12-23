_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E912 — Can uncertain extra ink reverse a proposed joining measurement?

20October2026 America/Chicago. Register before implementation/enumeration.

## Rationale and scope

H012 remains untested: some upper connections may follow a constrained composition
rule. E487/E488 provide primed historical handwriting samples but require objective
ink/shape definitions before native comparison. E360/E361 show shared strokes and
non-target ruling can obstruct physical reading. E364 qualified digital holes,
not the downward-branch feature below. E708 requires a named evidence question
rather than another generic key-fitting control. E911 exact-caption negative and
all prior results remain unchanged; this is a separate physical-measurement track.

Question: does the following proposed local upper-connector count behave
monotonically under adding ink? If not, endpoint masks of definitely/possibly ink
cannot by themselves bound the feature for uncertain pixels. This prerequisite
can be tested exactly without opening historical or manuscript images.
No language, character count, shared-letter identity or script is inferred.
This is not a test or confirmation/refutation of H012 on real writing.

No acquisition, URL, page, raw source image, historical pixel decoding, source
record-body parsing, native corpus, model or holdout is part of E912. Synthetic
grids only; the retrieval/page-reading history rule is therefore inapplicable to
this scope. Before any future image application run source history and review
its source roles, original exposures and closed budgets. No old view reopened.

## Fixed digital feature

Binary rectangular mask, integer0/1 only (Boolean refused), width/height1..16,
max256cells. Row-major integer mask encoding: bit(y*width+x)=ink. No padding,
thresholding, morphology, scaling, crop or inferred word/letter partition.

For each depth d in(2,3), foreground connectivity c in(4,8), in order
(d2,c4),(d2,c8),(d3,c4),(d3,c8): scan rows y with y+d<height. Find EVERY maximal
contiguous horizontal ink run [left,right) of length>=3 on row y. For its local
rectangle [left,right)×[y+1,y+d+1), partition ink under c-connectivity, excluding
the horizontal run itself. A full-depth attached branch is one entire component
that touches BOTH row y+1 and row y+d. Membership is expressed in ORIGINAL
row-major cell indices, with components/cells in sorted order. Outside-rectangle
connections are deliberately excluded and must not be interpreted as global
stroke topology or physical letters.

Retain every candidate including0/1branch cases. Candidate order y,left,right;
branch lists lexicographic. A qualifying local connector has>=2full-depth
attached branches. The score is the NUMBER of qualifying candidates for this
condition. It is not number of characters, writing units or true joining events.
8connectivity is a registered sensitivity, not a fallback primary result.

## Exhaustive experiment and predictions

Complete4×4grid universe: masks0..65535 in ascending order, all4conditions.
Separate implementations: run-scan/flood-fill versus independent interval
identification/union-find, no producer import by reference. For each mask retain
four scores and a SHA256fingerprint of the canonical complete candidate/branch
graphs. Independent byte-table equality checks all262144score values and all
65536per-mask graph fingerprints. Hash agreement is scoped computational evidence;
primary counterexamples retain full masks/graphs and are directly reconstructed.

Enumerate every single-pixel ink addition A->B=A|(1<<k) with bit k absent:
524288edges, each of4conditions separately. Count strict increases/decreases/
equalities. Retain FIRST decrease by ascending(A,k) per condition with both
complete bit masks/graphs/scores. No handpicked replacement if a witness fails.
Check all-unknown interval [empty,full] by every completion in the same universe:
retain exact support/min/max/firstwitness percondition. Do not assume monotonicity
or count only endpoints. Complete universe support is a finite4×4fact only.

Primary prediction: in EACH of the four conditions, at least one ink-addition
edge strictly decreases score AND empty/full endpoint scores are0 while some
intermediate completion score>0. Complete predictionTrue demonstrates failure
of the endpoint-bound shortcut for this measurement. False remains negative;
incomplete/failed required stage=None, preserve original absence/no rerun.
No rule/parameter/depth/connectivity/mask search expansion after outcomes.
Equality of implementations and presence of the counterexamples are separate
claims. No real-image/script/native discrimination or recognition claim.

## Qualification, process and limits

Before actual4×4 enumeration: hand-known empty/solid/two-branch/merged-branch/
detached/shallow/too-short/diagonal/outside-rectangle fixtures, invalid shape/
nonbinary/Boolean/depth/connectivity/ref/mutation cases. Independent exact3×3
entry on owned fixtures; real owned success/failure/timeout controller controls.
Pure final auditor qualified against altered table length/bytes, graph hashes,
counts/witness order/bit relation/graphs/condition order and prediction/status.
Known positive AND negative controls; a pass must not be hardcoded.

Freeze exact code, qualified inputs/checks, selected runtime identities, local
registration/release commits and completed launch permit before actualrun. Two

CPUonly1process at a time, expectedseconds-to2minutes, RAMestimate64MiB,
scope48MiB including code/fixtures/tables/receipts/indexarchives/sealreserve,
project-local TEMP/cache/env, no downloads/environments. Disk154/NTFS140 policy
unchanged. Notify before longrun with caps and checkpointplan; no Azure need.

Plain-language report question/approach/findings/limitations/next, concise state,
append logs/seal/local useful commits. Next conditional historical-source role/
pixel-support audit must precede any real-image application; exact4×4support
is not a scalable sharp-bound method for arbitrary photographs. Do not count
digital branches as letters or treat headline resemblance as language evidence.
Preserve raw/checksums/separatewitnesses/uncertainty/frozennegative results/
16oldpartials/E901nonpass/missingoriginals/splits/exposure/exclusions/holdouts/
LFS/map. No native/protected values, publication/contact/cloud/reset/push.
GoalACTIVE toward~1%authorized replenished allowance with finish/commit reserve.
