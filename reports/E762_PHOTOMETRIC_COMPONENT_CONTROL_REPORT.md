_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E762 — Printed contrast controls pass; reference ownership remains unsolved

16 October2026 America/Chicago; execution17OctoberUTC. COMPLETE/CLOSED.
P0 correctness PASS; P1 all photometric controls PASS; P2 diagnostic PASS;
P3 expected constant/neighbor refusals PASS. No native transfer performed.

## Plain-language explanation

**Question.** Can the instrument separate ink from paper when brightness changes,
and does that solve its tendency to pick the wrong large stroke?

**Approach.** Used all five already exposed printed examples. Applied five fixed
brightness transformations, compared a fixed cutoff with an image-derived split,
and added blank-image and deliberately larger-neighbor controls. Kept original
images, all components and every failure; no native image was reopened.

**Findings.** All25 transformed examples passed the image-derived measurement's
original presence/position gates. The old cutoff failed all five faint examples.
Blank images caused abstention. The larger neighboring mark caused all five
intended-reference gates to fail, despite unchanged original writing. Thus better
intensity separation does not identify which stroke belongs to the target.

**Limitations.** These are five supplied printed regions under artificial changes,
not25 independent specimens or tests of real parchment/handwriting. Pixel masks
are not pigment truth; a detached dark mark need not be intentional or linguistic.
No word boundary, sign identity, historical rule, language, sound, key or meaning
was recovered. E758 remains failed and closed; this does not rescue its case.

**Next step.** Retain this narrow control capability without another native trial.
Independent historical rules or physical reference boundaries are still needed.
The retained Haines citation names Rose1874's partial Ars notaria edition; a
separate source-bound trace could admit that version, retaining its disputed
attribution and distinguishing it from the still unread Mentz1912 edition.

## Design and complete outcomes

Preregistration `b45e42c6e`; qualified code/audit freeze `fc4cd5ea7`, before printed
pixel decoding. Exact source hashes/hints are inherited from E757's unchanged
five PNGs and annotation freeze. Numerical decoding only, no additional view.
New selector maximizes the registered exact rational two-class separation score
over1..255; lowest threshold breaks ties, constant images abstain. No hints enter
thresholding or body selection. E757's component/body/candidate/gate code remains
unchanged. Annotation comparisons use explicit derived-canvas coordinates.

| Fixed condition | Adaptive thresholds, rows1–5 | Adaptive complete five-row gate | Fixed128 row passes |
|---|---|---|---:|
| I0 unchanged |134,133,134,133,120|PASS|5/5|
| I1 half contrast+32 |99,98,99,99,92|PASS|5/5|
| I2 quarter contrast+160 |193,193,193,193,190|PASS|0/5|
| I3 half contrast+120 |187,186,187,187,180|PASS|5/5|
| I4 half contrast+32+vertical gradient |129,128,129,129,131|PASS|5/5|
| C0 constant160 |none,none,none,none,none|all5 abstain|not run|
| C1 larger-neighbor canvas |125,128,128,124,120|all5 intended-reference FAIL|not run|

Each photometric gate preserves all five rows, including the no-detached-dot
fifth case and strict relative vertical order of the first four dots. Masks and
centroids need not be identical across transforms: these are gate passes, not
exact photometric invariance. I4 relative coordinates change slightly. Thresholds
were computed by the frozen rule, not selected to maximize a successful row.

C1 preserves every original pixel in the left rectangle, then adds an explicitly
synthetic larger black rectangle on a white canvas. All five failures include
BODY_HINT_IOU and CANDIDATE_COUNT; body overlap is0. A relative coordinate, where
available, refers to the wrong large component and has no intended-word meaning.
Appended pixels have no historical-source coordinates. No mark was deleted or
human hint passed into the picker. C0 has no selected threshold or invented mask.

## Correctness and preservation

Twelve source-free fixtures pass. All4,096 length6 arrays over levels0..3 agree
with independent exact within-class squared-error minimization, including ties,
constant abstention and threshold masks. Unchanged E757's22fixtures/65,536binary
patterns/103,696components are hash-bound; no fresh replay is claimed here.

The actual-data audit imports no producer selector/measurement/gate helper.
It reconstructs all transforms with NumPy, threshold/score with rational squared
error, components with the separate union-find reference, and geometry/gates with
rational arithmetic. It checks45bindings,35arrays,55measurements,95components,
525,054ink memberships and2,362,500derived L samples exactly. Maximum floating
discrepancy2.22e-16 is below the frozen1e-12 tolerance; masks/boxes/memberships are
exact. Shared Pillow codec/L conversion, runtime and primed human hints remain
limitations; this is same-session independent verification, not external review.

Earlier E448 controls/E449 native registration failure and E552's failed all-case
pixel-bottleneck margin illustrate why control success cannot establish native
readiness. E552's erased/absent observational ambiguity remains; E762 neither
resolves it nor reopens those experiments. No pigment/stroke/unit claim follows.

An initial registration used a nonexistent descriptive filename and stopped
before pixel decoding. Failed script/receipt are preserved; correction binds
the actual existing E757_code_freeze.json without changing its contents.
Three unique guards finish0 without Disk154/NTFS140 events. Measurement took
7.87s; numerical artifacts9,117,632bytes across92 frozen paths. Sources, exact
arrays/masks/memberships, negative controls, code and errors stay project-local.
image view, source acquisition, environment, GPU/Azure, reset, publication,
contact or push. E758's prior twoTRAINviews remain separately logged. Structural
measurement is not translation; no decipherment is established.
