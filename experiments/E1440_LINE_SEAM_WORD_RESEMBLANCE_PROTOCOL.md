# E1440 — Do words across verified line joins resemble each other unusually closely?

Cycle 74 block 1. The cycle 73 review selects seam-local
spelling dependence versus exchangeable same-side endings.
E1108 and E1153 tested cross-line glyph context. E188 tested
repetition within lines. E1411 tested same-line substitution
donors and E1420 tested q-count persistence. This design tests
whole-word distance across verified line joins at fixed endpoint
pair, literal lengths and donor inventory. Park earlier gallows
and spacing scopes.

Use exact E1165 TRAIN frames and the phase-specific E1361
geometry archive. Verify that all line IDs, loci, group labels
and glyph counts agree and every linked pair stays on one
folio side. Keep all E1361 links and no others. For each link,
the word at the start of the later line is the target and the
word at the end of its predecessor is the actual donor.

Define a donor cell by folio side, donor literal length and
donor final character. Exchangeable reassignment uniformly
permutes labeled donor occurrences within a cell, keeping each
target and slot fixed. Count duplicate strings by occurrence.
For each link compute unit-cost Levenshtein distance divided
by the maximum of the two word lengths. Compare the actual
distance with the exact expected distance over the eligible
donor occurrences. The target's length and opening character,
and the donor's length and closing character, are fixed under
the reference. The fixed target and same-side inventory also
preserve any broad shared vocabulary. Retain all link and
stratum identities and integer distance summaries.

An informative link has at least two attainable distance
values. Its status is invariant to the reassignment. Require
at least 40 informative links in 12 physical groups per
witness. Report all links and the mean over the informative
ones. Positive expected minus actual distance favors seam
resemblance. Use equal physical-group weights, 2,000 paired
group resamples, seeds 1440000 and 1440001, and the E1416
near-zero rule. Use .025 normalized edit units as the frozen
effect margin. SEAM_RESEMBLANCE requires means above .025
and positive lower endpoints in both witnesses. SEAM_DIVERGENCE
requires the mirrored result. SMALL_RESIDUAL requires both
intervals inside [−.025,.025]. Otherwise UNRESOLVED or
UNASSESSABLE_SUPPORT. A reproducible difference can reflect
local lexical use as well as copying. The geometry fixes
transcription order without verifying writing time.

Two E1165 TRAIN frame passes and one phase-specific E1361
numeric pass per phase. Prior E1361/E1420 and E1404 histories
and exact closures retained. No raw, image, external,
annotation, protected data or prior runner. Audit with an
independent distance matrix, multiplicity-weighted exact
reference, and alternate bootstrap. Owned checks cover distance
operations, repeated donors, fixed endpoints, and agreement of
reference expectation with exhaustive small permutations. 90
seconds per phase, 4 MiB per archive. Preserve original failures
and retire unused passes.
