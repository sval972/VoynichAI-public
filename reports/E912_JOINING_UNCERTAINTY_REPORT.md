_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E912 — Extra ink can reduce a proposed joining count

20October2026 America/Chicago (actual UTC21October). CLOSED.
P0PASS_SCOPED_PROVENANCE; P1ENDPOINT_BOUND_SHORTCUT_FAILS_IN_ALL_FIXED_CONDITIONS;
primarypredictionTrue. All owned children ended. Synthetic pixels only.

## Plain-language explanation

**Question.** Can we safely measure possible upper connections in handwriting
by looking only at an image containing definitely ink and another containing
all possibly ink?

**Approach.** Before inspecting any real handwriting, we defined one local
digital feature: a horizontal ink bar with at least two separate downward
branches. We tested every possible4×4black-and-white grid, at two depths and
with two explicit rules for whether diagonally touching pixels connect.
Two independent algorithms checked the feature and every one-pixel ink addition.

**Finding.** Adding one pixel can join two lower branches together and REDUCE
the measured count. This happens in all four fixed conditions. Both a completely
empty grid and a completely filled grid score0, while some intermediate grids
score1. Those two endpoint images therefore fail to bound the possible value.
We kept the first counterexample in the registered order, not a preferred shape.

**Why it matters toward decipherment.** Photograph uncertainty can change the
topology of a stroke. A simple count of apparent branches must not silently
become a count of letters or evidence of a shared writing system. This test
eliminates one unsafe uncertainty shortcut before a possible H012upper-joining
comparison. It supplies a measurement constraint, not a reading of Voynich.

**Limitations.** These are synthetic4×4pixels and one deliberately specified
feature. They are not historical handwriting, representative glyphs or real
uncertainty probabilities. A page ruling can resemble the feature. The local
rectangle deliberately excludes outside connections. No script, language,
sign identity, segmentation, sound, key or meaning follows. H012has not been
tested on real writing. Exact support on this small grid is not a practical
exact solver for uncertain large photographs.

**Next step.** Before applying a joining measurement to historical material,
audit a declared source's ink/annotation and writing-region support. Known ink
or line-region controls would qualify a needed physical-measurement capability;
they would not supply letter truth. Source scale, ink uncertainty, non-target
ruling, damage and comparison roles must be fixed before measurements. If those
inputs are unavailable, retain NOT_READY. Do not resolve uncertainty by picking
a threshold after outcomes or launch a native comparison from these toy grids.
Any new acquisition/page/pixel scope requires its own source-history/manual
prior review, registration and qualification. No automatic grid/depth expansion.

## Fixed feature and exact universe

For each row with enough following rows, inspect EVERY maximal contiguous
horizontal ink run of length>=3. Excluding that row, partition ink in its local
width×depth rectangle. A branch qualifies only when one entire component touches
both the first and last lower rows. A candidate qualifies with>=2such separate
branches. The score counts qualifying candidates, not letters or true joining
events. Candidate order, original cell indices and all0/1branch cases remain
in the canonical graph. No padding/threshold/morphology/crop/rescale occurs.

All65536masks in ascending row-major bit order were processed for(depth2,c4),
(depth2,c8),(depth3,c4),(depth3,c8). Production scans runs and flood-fills local
components; the separately written reference identifies maximal intervals and
uses union-find. Separate score inventories enumerate parent/added-bit versus
child/removed-bit order and recover the same first parent/bit witness.
No reference imports producer interpretation.

Independent byte equality covers262144score values and65536per-mask SHA256
fingerprints of complete candidate/branch graphs. The latter are fingerprint
agreement, not a hash-free direct comparison of all graph objects. Primary
decrease and maximum witnesses retain full masks/graphs and are directly
reconstructed by the reference in the final audit. Original score tables,
fingerprint tables, witness records and all code are preserved.

## Original exhaustive results

Each condition has524288single-pixel-addition edges; total2097152condition-edges.
Counts describe a finite universe, not image error probabilities or sample
sizes of independent biological/manuscript observations.

|Depth|Connectivity|Score increases|Score decreases|Unchanged|Masks scoring1|First decrease mask IDs|
|---:|---:|---:|---:|---:|---:|---|
|2|4|5194|1226|517868|736|1367→1399|
|2|8|5454|1486|517348|800|1367→1399|
|3|4|608|164|523516|65|21847→21879|
|3|8|676|228|523384|77|21847→21879|

All other masks score0. Exact all-unknown completion support is{0,1} in each
condition, minimum0/maximum1; empty/full both0. PredictionTrue requires a decrease
AND failure of endpoint bounds in EACH registered condition. It qualifies this
measurement limitation, not a script or model. Connectivity sensitivities remain
separate; no convention chosen to improve a later source result.

For both depth2conditions, firstA1367is1110/1010/1010/0000, firstB1399is
1110/1110/1010/0000. Adding bit5(row1,column1, zero-based) merges the two lower
components and changes1→0. At depth3, firstA21847is1110/1010/1010/1010 and
firstB21879is1110/1110/1010/1010; the same addedbit yields1→0. Full graph
memberships distinguish merged branches from inferred physical writing units.

## Scientific correctness and process scope

25qualification cases include hand-known empty/solid/two-branch/
merged/detached/shallow/short/diagonal/external-rectangle controls, exact branch
cell membership, strict invalid shapes/nonbinary/Boolean/depth/connectivity
refusals and all512three-by-three masks across4conditions. The3×3universe is
not substituted for the4×4actual experiment. Fresh real A/Bworker entry and
three owned success/failure/timeout controls passed. Feature-positive and
feature-negative fixtures plus a valid negative aggregate audit avoid assuming
the scientific prediction must pass.

The pure final auditor rejects18owned
corruptions: score/hash lengths or bytes, summary/count type/condition order,
prediction/endpoint/witness/graph/maximum/role/mode/hash/unknown key/nonfinite
time changes. Five actual driver cases on3×3only cover good/Afailed/Bfailed/
missing-result/deadline. Failed synthetic children are deliberate controls,
not actual research partials. Original source-free tests passed without repair.

Registration524ff1aa3, qualified release
c4762c1b3, completed permit
before actual enumeration. Freeze binds127project paths and
3selected existing runtime identities, not a complete
-I -S -B, isolated/no-site/no-bytecode, fixed synthetic universe and exclusive
project output paths. Exact child commands/PIDs/parent/UTC/rawstdout-stderr
hashes/returns/terminal state and flags independently checked. No model/image

Actual guarded pipeline17.077s;
original final5.045s, actual below45s and
final kill-timer claim. All guards0/no stop/no storageevents/allchildrenended.
No active reading intent, source exposure, scientific rerun or output repair.

## Preservation and research meaning

E364digital-hole control/E360–361shared-stroke unknowns/E487–488historical
source observations unchanged. Historical samples are primed/later/damaged or
role-limited, not ready comparative inventories. E911exact-captionnegative/
closedwindow, E910originalappendixselection/negative, E908alignmentfailure/
E909datelimit and E904rejectionfailure remain. This named openH012measurement
prerequisite is not a generic cipher-key success or an old negative rescue.
H012stillproposed/untested on handwriting, H013and all language claims unchanged.

Raw/checksums/separatewitnesses/uncertainty/frozennegative results/16oldP0partials/
E901technicalnonpass/positive-reportabsence/oldmissingoriginals/47TRAIN/28VAL/
26FINAL/split-exposure/publicexclusions/holdoutclosure/LFS/old-to-newcommitmap
preserved. All artifacts/TEMP/cache/env insideproject, scope48MiB including
archives/reserve, no downloads/environments/network/GPU/cloud/model/nativebody/
protectedstatistics/thresholdfitting. No push/publication/contact/reset. Goal
ACTIVE toward~1%authorized replenishedremaining, latest80%, withfinishreserve.
Structural fit is not translation; no decipherment established.

Protocol experiments/E912_JOINING_UNCERTAINTY_PROTOCOL.md.
Original final results/E912/v1/independent_audit.json.
Exposure data/metadata/E912_exposure_log.json.
