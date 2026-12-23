# E1236 — Test complete recorded spacing under the matched fitting policies

Cycle 33 block 4. See
[the decision packet](20261104_CYCLE33_CUT_RECOVERY_DECISION.md).
Freeze code, scientific checks and exact passes before accessing
any study payload.

Keep all 2,137 E1235 lines, their grouped glyph strings, physical
folds and original exclusions. Reproduce the original and permuted
pooled fits in both directions. Use the E1193 forward original
tables and counts, recreate the reflected original and both
E1235 shuffled fits on their original physical-group training
folds, and use the same E1205 shared count prior. The query is the
complete unspaced glyph sequence for every line of a leaf. It
includes neither word counts, cuts, nor a separate first word.

Compute the log probability of the observed glyphs and their
complete recorded mask, with the actual counts charged under
the shared prior. Subtract the unrestricted glyph log probability
to get the joint posterior log score of the recorded masks. Rebuild
the unrestricted spectra and check the archived E1234 original
and E1235 control numerators. In the secondary decomposition,
condition both rivals on the exact observed count vector and
score placement. Its gain plus the observed count-posterior gain
must reproduce the primary mask gain.

Use equal physical-group means in bits per original line and
2,000 paired draws with seeds 1236000 and 1236001. The primary
original-minus-permuted mask advantage must exceed .05 in both
directions and both witnesses, with all lower limits above zero,
for ORIGINAL_MASK_GAIN. The reverse thresholds give
PERMUTED_MASK_GAIN. All ranges inside ±.03 give MASK_GAIN_EQUIVALENT.
Otherwise UNRESOLVED. Report placement and count contrasts as
diagnostics. This score concerns the probability of recorded
transcription breaks. It does not measure exact decoder accuracy,
establish physical word units or identify historical reading direction.

Use one pass per view and phase on the exact E1165 derived TRAIN
frames and phase-matched E1193, E1205, E1234 and E1235 archives.
Both frame history checks missed the bounded index. Prior identities
and exposure were manually reconciled from E1182, E1205, E1234
and E1235. Qualify by summing over all small masks and checking
the whole-leaf posterior arithmetic under the shared count law.
Forecast under five minutes and 32 MiB output per phase, with
caps of 900 seconds and 128 MiB. The auditor starts only after
producer completion. No raw, image, protected or external input
and no reopening of earlier scopes. Preserve partial results and
retire unused passes after failure without retry.
