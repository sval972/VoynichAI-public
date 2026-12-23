# E1442 — Does the opening-word law differ after its first sign?

Cycle 74 block 3. Compare a shared junction law with an
opening-specific second-sign law. E1108 tested transfer at
the first sign and E1153 tested full-line literal carry versus
reset. E1342 tested second-sign carry at ordinary spaces.
This test supplies the first sign and compares real line
openings with the first ordinary junction inside a line.
Park E1440/E1441 distance designs.

Use the same exact E1165 TRAIN frames and E1361 line links
as E1440. Verify all identities and preserve link exclusions.
Create one opening target for each verified link, the first
word of the later line. Its preceding endpoint is the last
sign of the previous line. Create one ordinary target per
admitted line, its second word, with the last sign of the
first word as preceding endpoint. Exclude target words shorter
than two literal signs. Predict the second literal sign over
the sealed alphabet. The common exact cell is preceding
endpoint, first sign, and exact literal target word length.

In each off-fold cell match opening and ordinary training
counts to the smaller pool using SHA256 ranks over witness,
target source index and role, then source index. For a shared
background, smooth the off-fold global second-sign distribution
with half counts, then shrink the pooled exact first-sign and
length cell to global with eight pseudo-observations. Fit
OPENING and ORDINARY from their matched donor sets with eight
background pseudo-observations each. SHARED is the arithmetic
mean of these two probability distributions. It pools both
roles with equal weight. Models are identical apart from
their use of role-specific donor frequencies.

Primary scoring is on verified line-opening targets with
at least four donors per role in the exact off-fold cell.
Require >=60 retained openings in >=12 physical groups per
witness. Report all opportunity counts and matching support.
Report OPENING minus SHARED and OPENING minus ORDINARY,
group-weighted bits per target, 2,000 paired group resamples,
seeds 1442000 and 1442001, E1416 near-zero rule. OPENING_GAIN
requires both mean contrasts > .01 and positive lower
endpoints in both witnesses. SHARED_GAIN requires OPENING
minus SHARED below −.01 with negative upper endpoints in
both. SMALL_GAP requires both contrast intervals inside
[−.02,.02] in both. Otherwise UNRESOLVED. A gate failure
is UNASSESSABLE_SUPPORT, with separate summaries for any
passing witness. A gain would show a cue beyond the first
sign within this comparison. It would not identify writing
chronology, semantic units, or the cause of the line effect.

Four exact derived E1165 TRAIN frame passes and two matching
E1361 numeric passes. E1404/E1361/E1440 history and exact
closures retained. No raw, protected, image, annotation,
external data or nested historical runner. Owned fixtures
verify opening and second-word roles, length eligibility,
off-fold isolation, matched counts and normalization. Audit
uses alternate selection, exact rational probabilities and
independent group resampling. 90 seconds per phase and 4 MiB
per archive. Preserve original failures and retire unused
passes.
