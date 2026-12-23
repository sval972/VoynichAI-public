# E1905 - Complete hidden-space recovery in two known prose sources

## Decision

In E1900 a model of signs facing a trial division gave higher
complete-partition probabilities than productive spelling in
both Voynich transcriptions. E1902 and E1903 narrow that pattern
to portable cues extending beyond q and y. E1904's shared-geometry
comparison with a paired historical edition did not complete.
Keep that scope closed. The standalone control asks whether the
facing-sign advantage also occurs in ordinary known prose.
An advantage in both known sources shows that the sign pattern
can arise under known writing conditions. A spelling advantage
in both leaves the observed Voynich direction distinct from
these controls. Mixed directions or weak margins leave generic
behavior open. This test has no manuscript-matched geometry or
native contrast. Its scope is two passages collections from
two source editions, each with exact word divisions in the
archived views.

## Source and preparation

One producer and one auditor pass of the exact two E087 Latin
and English FIT paragraph-span ledgers in the registration.
E087 preserves normalized forms, unchanged original token
identities and span boundaries. E339 already checks the eligible
whitespace-adjacent pair rule and separately reports a natural
context result, not this complete segmentation comparison.
The bounded history returns UNKNOWN on both hashes. Reconcile
against E085–93, E339 and E1896–1904. E087 calibration
and evaluation text, raw source bodies, E008, E013, images and
all other scopes stay closed. Read each compressed file once,
verify its exact hash, stream the fit-only record projection and
retain paragraph, group and span identities in deterministic
hashes. No new corrections or word normalization. No retry.

Use E339's consecutive word/delimiter/word rule. Form disjoint
seven-word windows from each eligible contiguous run, from
its start, leaving any short remainder. Do not bridge a
paragraph, punctuation, unsupported span or hyphen boundary.
Exclude windows over 84 codepoints. Within each source, choose
the first 22 original E087 FIT groups by frozen identity hash
among those with 16 or more windows. Score the first 12 windows
by identity hash per chosen group. Insufficient group support
closes as unassessable without a smaller-panel rescue.

Assign groups by their rank modulo five. In each fold, take
256 fitting windows by round-robin over the surviving other
groups, in group and window hash order. All models get exactly
1,792 words for each fit. The target group is absent from its
fit. Prose groups are books of one Latin work or entries of
one English work. They do not represent independent authors,
manuscripts or languages. Window breaks are analytic, and their
length is a design constant. Actual word count and cuts are
withheld from the estimator, which retains E1900's shared
three-word minimum and fitted continuation law.

## Scoring, evidence rule and limits

Reuse E1900's normalized complete-partition solver and unchanged
WIDTH, EDGE, SPELL and AUG models. Fit each source separately.
The primary metric is EDGE minus SPELL posterior log probability
of the complete recorded partition, in bits per recorded word
with equal weight per held source group. Preserve exact recovered
partition rates and improvements over WIDTH as descriptors.
Require the same direction in both sources with absolute point
and every group-deletion margin above .025 bits plus grouped
2,000-resample intervals clear of zero. Repeat with the fixed
language-specific seeds starting 1905000 and 1905100. A joint
equivalence outcome requires both complete intervals, all
deletions and points strictly inside ±.025 bits. All other
supported cases remain open. Report score and exact recovery
separately. No origin, word meaning or physical-boundary claim.
The inherited E1847 diagnostic flag uses a .02 margin.
Only the .025 rule above determines the E1905 outcome.

Verify interval scoring against the exact partition oracle on
invented data and the projection against disjoint-window and
punctuation controls. Require both complete invented phases
with varied spelling, nontrivial successful edge controls and
exact phase receipts before freezing. Clear model caches and
collect unreachable folds before creating the next fit. Stream
the decompression up to 192 MiB, with 2 MiB per paragraph.
Expected under two minutes and 4 MiB outputs per phase, hard
240 seconds and 512 MiB. Checkpoint by fold and persist observed
time and peak on failure.
