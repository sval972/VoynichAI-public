# E1900 - Predicting a full editorial segmentation with all spaces hidden

## Decision

E1876 uses signs on either side of a given position to identify
a recorded space, and E1228 improves predictions of entire
unspaced lines without measuring exact full-line recovery.
E1899's historical detector does not meet manuscript decision
requirements when one space is removed and the candidate is
hidden. This study changes the comparison. All recorded spaces
are hidden at once. Ask whether an independent native edge cue
adds enough information to recover the complete recorded
partition beyond a productive spelling prior. This is a
different endpoint from whether an unspaced string is probable
or whether two supplied cut positions can be classified.

## Scope and candidates

One new E008 derived TRAIN producer and auditor pass only,
SHA256 b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
The bounded history returns UNKNOWN, reconciled with E008,
E1228–29, E1842, E1876 and E1899. Prior passes stay closed.
No from-source retranscription, image, external, raw, historical
or protected input. No retry. Keep ZL EVA and IT EVA separate.
Use all strict lines of three or more recorded words. Retain
the opening word for fitting, while hiding its true position
and every other break in evaluation. Compare at fixed held
physical-group folds. Resolve no natural disputed readings.

Each model sees only concatenated literal characters, total
line length, and the common eligibility assumption that a
line contains at least three words. Every partition satisfying
that minimum has positive support. Actual word count, word
widths and position of the first break are hidden. Reuse the
E1842 normalized spelling law, with opening, body and final
roles determined by the candidate partition, and smooth each
role's width histogram by one mass of the positive geometric
prior 2^-width. All models use those same width laws and a
common geometric count continuation estimated off fold.

WIDTH uses shared width and count factors only. EDGE adds
the full E1876 marginal log odds for the facing characters at
each candidate cut. It uses the original noninitial, paired
inside-versus-outside training counts. SPELL multiplies WIDTH
by the per-segment spelling law. AUG adds the same edge cue
to SPELL at fixed half strength. The odds multiply candidate
partition weights, which are normalized over all admissible
partitions of the given string. This is a conditional
comparison of recorded segmentations. No claim of a normalized
unspaced-string generator is needed for the edge tilt.

## Frozen decision

Calculate exact partition posteriors, a deterministic maximum
path with lexicographic ties, and the probability of a cut at
each position using forward/backward dynamic programming.
The primary measures are log probability of the original
complete partition in bits per original word, and exact
maximum-path recovery per line. Equal weight to each physical
group after pooling its lines. Require 25 groups and 200
lines in each witness. AUG must exceed both SPELL and EDGE
by .025 bits per original word and 1 percentage point exact
recovery, at the point and every group deletion with positive
group intervals in both witnesses. Use 2,000 grouped draws
with seeds 1900000 and 1900100 plus fixed contrast offsets.

Also report position-wise Brier score, maximum-path boundary
precision and recall, and accuracy among positions with
posterior cut probability at least .90. Retain original
and recovered partition identities as fold hashes. Passing
an exact editorial recovery comparison cannot establish
physical glyph or original word boundaries.

Before intake, verify exhaustive enumeration, all posterior
masses and marginals, forced minimum-word cases, and both
full-size separate invented phases. Expected under 230 s
per phase, hard 300 s, 512 MiB and 16 MiB. Checkpoint each
fold and keep original failures.
