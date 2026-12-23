# E1616 — Predict spelling order while holding all adjacent sign counts fixed

## Observable and rival predictions

Use only the exact E008 TRAIN conversion, checksum reconciled in
E008, E1588 and E1613–15 after the bounded history miss. Two passes,
one producer and one auditor. Use the two strict literal EVA witnesses
separately. Omit the first actual word and keep the frozen tail roles.
Retain lowercase ASCII words of lengths 5 through 14 in all three roles.
Keep the original line identity and excluded-count ledger. No protected
outcome, raw, image, outside source or old experiment replay.

For each query supply its role, length, first and last signs and the
entire multiset of directed adjacent sign pairs. Enumerate every distinct
spelling with those counts and endpoints. Keep only mobile classes of
2 to 128 spellings. Retain counts for immobile and over-cap occurrences.
There is no fitting-vocabulary restriction on alternatives. A class is
unseen if every candidate is absent in the query role outside the
physical fold. Preserve every supported menu and its query disposition.

A position-invariant first-order law ties exactly over every class,
because its factors depend only on the supplied transition counts.
UNIFORM gives each distinct spelling equal mass. Fit two rivals using
the same off-fold words of each exact role and length. Both use an
eight-event prior from the same position-invariant bigram table with a
half count per sign. POSITION adds the absolute destination slot to
that bigram table, without a second preceding sign. CHAIN instead adds
the second preceding sign and pools over all slots. Its first transition
uses the same baseline bigram table. Each law multiplies transition
probabilities and normalizes over the complete class. Starting sign
probability cancels exactly. Store exact rational candidate probabilities.

## Frozen support and score

At least 60 mobile words in 15 groups must be available in each witness
before fitting or scoring. The unseen class stratum requires 20 words
in 10 groups per witness. If only this secondary gate fails, preserve
supported scores and report the joint choice unassessable. No model is
favored unless it beats both the other fitted law and UNIFORM by more
than .02 bits with lower range above 1e-10 on both cohorts and witnesses.
Otherwise preserve both individual comparisons and report unresolved.
Use equal-group mean correct-spelling log2 gain, 2,000 paired whole-group
draws at 1616000 plus ten times witness index plus stratum index.
Report the descriptive range and count group means below -1e-10.

Verify exact enumeration against exhaustive vertex permutations, cap
refusal, stationary ties, complete normalized mass, model differences,
both scope paths, native gzip JSON Lines framing, and complete audit
candidate retention. Expected under a minute per phase, hard caps
180 s, 512 MiB, 16 MiB final and 4 MiB progress. Preserve partials
and close unused passes on failure. No score-guided thresholds, class
rescues, retries, model tuning or source expansion.
