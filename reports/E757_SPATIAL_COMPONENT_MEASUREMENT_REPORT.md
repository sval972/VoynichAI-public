_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E757 — Positional measurement passes on five supplied printed sign regions

16 October2026, America/Chicago. COMPLETE/CLOSED. P0 integrity PASS; P1 one-
observer crop localization PASS; P2 primary printed-control PASS; P3 both
prespecified sensitivities PASS. No native accuracy or decipherment claim.

## Plain-language explanation

**Question.** Can a simple measurement retain the difference between dots at
different positions around a printed shorthand sign?

**Approach.** Used all five previously exposed Roman ending examples from E752.
Manually isolated their complete printed signs and froze those regions before
implementing the measurement. Qualified the connectivity code on every binary
4×4 image, then measured all five examples under three fixed ink thresholds.

**Finding.** Each of the first four signs has one detached-dot candidate, and
their vertical positions remain in the expected order. The fifth sign, described
by the observer as having a crossing stroke, has no detached-dot candidate. All
three thresholds pass the complete registered criteria.

**Limitations.** We supplied the sign boundaries and human body/dot hints. These
are printed reproductions, already seen and labelled, not a blind test of natural
handwriting. The software does not recognize a crossing stroke or read a word;
it measures connected ink. No Voynich sign values, meanings, key or language are
established, and the complete historical grammar is still missing.

**Next step.** A later physical TRAIN pilot would need a separately registered
question with source ownership, uncertain unit boundaries and alternatives
preserved. This result does not authorize opening native material. The named
Mentz1912 critical edition remains a documentary lead requiring source admission
before any historical encoder. Do not reopen the failed native OCR or old grids.

## Source and frozen annotation

The unchanged E752 PDFpage17/printed384 PNG has3232×5186pixels and SHA256
`5eff3a747697e84887f9ee1abc4f6a815df420d4a18ec9f906480ad4830057e5`.
Its source PDF and all17 prior observations, including provisional Greek readings,
are preserved. This scope uses all five Roman ending rows only, not word notes.

One full-page view was transported at2496×4005, with that resize disclosed. Five
fixed lossless crops were then viewed once each at original resolution. All
complete glyphs, at least15pixels of visual margin and absence of neighboring
Latin label ink were judged adequate by the same primed observer. No rectangle
or hint changed after those views. Annotation commit `542f36f16` precedes
component implementation. NumPy slicing independently checks all877,500 crop
channel values against the source; no source replacement, enhancement or OCR.

Human hints are used only to evaluate the resulting boxes. The measurement itself
receives frozen L samples and the threshold, with no label, body or dot hint.
This supplied-boundary condition is material to any future generalization.

## Measured results

For the primary threshold128, vertical position is normalized to the measured
body's top=0 and bottom=1. Values beyond1 are permitted and mean below the body.

| Source row label | Body ink pixels | Dot-candidate ink pixels | Relative vertical position |
|---|---:|---:|---:|
| cla |4205|617|0.0805|
| cra |5102|594|0.3371|
| cima |4524|492|0.7170|
| cina |4900|376|1.1661|
| clac |5212|none|not applicable|

Every body meets the20pixel height condition and0.5hint-IoU requirement. Each
first-four candidate fits its frozen modifier hint; the first three are in the
right half relative to the body. All required criteria also pass at64and192.
No best threshold, excluded row, speck removal, recrop or new example was used.

There are15threshold cases,27components and78,040ink memberships across them.
These reuse the same five images and are not27independent observations. Full
component memberships, exact bounds, rational centroid numerators, source origins,
L samples, masks and all threshold-specific decisions are preserved in the
measurement records. The fifth case's
single connected shape establishes no detached candidate under this instrument;
crossing-stroke recognition was not implemented or tested.

## Scientific correctness and independent audit

Fourteen component/contract fixtures plus eight decision fixtures pass, including
threshold equality, diagonal connectivity, exact20%candidate limit, height,
centroids, body ties, coordinate translation, false order, extra dot and wrong
hint cases. Before control measurement, all65,536binary4×4patterns were compared
exactly between stack flood-fill and independent union-find:103,696components
agree in membership, area, bounding box and centroid. This finite qualification
is not a proof over all image sizes or an estimate of handwriting accuracy.

Qualification code commit `b0b9c52c6`; qualified measurement/audit freeze commit
`822156f69`, before numerical control measurement. The actual independent audit
imports no producer component/measurement/evaluation code. NumPy arrays, union-
find and rational geometry reproduce all masks,27components and all gates. Maximum
normalized floating discrepancy is2.22e-16, below the frozen1e-12tolerance; pixel
memberships/boxes are exact. Shared Pillow L conversion and human annotations
remain explicit assumptions. Mechanical audit cannot externally certify readings.

The exhaustive comparison took about7.5seconds; measurement about1.5seconds.
All six machine guards end0 with no physical storage events. Measurement artifacts
native/DCS/CATMuS/holdout body, network, new environment, GPU/Azure, reset,
publication, contact or push. All artifacts/cache/TEMP remain project-local.
This fixed printed-control scope is closed and does not establish translation.
