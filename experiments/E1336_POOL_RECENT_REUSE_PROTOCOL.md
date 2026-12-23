# E1336 — Earlier same-length pool versus most recent eligible word

4 November 2026. Cycle 53 block 1. Prospective TRAIN comparison.

E1334 underpredicted adjacent exact repeats at fixed lengths, while E1335
closed the pooled gap when supplied the entire line inventory. Test two
proper predictive laws that construct reuse opportunities from the prefix.
POOL samples uniformly from earlier same-length occurrences. RECENT
reuses only the most recent such occurrence. They differ when an earlier
same-length spelling intervenes between the target and an older match.
This contrasts repeated access to a growing inventory with one-slot
same-length memory.

E1207 compared fixed one-back and two-back donors with target length
unknown. E1210 and E1211 used a single latent line word. E1282 compared
frequency, uniform-type and baseline weighting at fixed reuse mass.
E1290 and E1291 used donors from earlier lines. None makes this same-length
pool versus most-recent comparison against E1334's frozen law. Select
this prediction. Another attribution with the observed inventory or
validation transport would leave the mechanism question open.

## Frozen laws and decisions

Rebuild the exact E1334 CHOICE law from the enlarged E1329 IT TRAIN
population and frozen weights, using the original other-fold fits and
consensus labels. No new fit. Use all 679 matched lines in 43 groups per
transcription. Give the entire tail length vector and total K but no
original first-word observation. The base forecast at each slot is the
proper E1334 line-marginal conditional spelling law given the observed
prefix. Use it identically in both reuse laws, regardless of which route
might have produced the prefix. Verify that the base word scores telescope
to the original full tail probability at the given lengths.

When a same-length donor exists, use the base law with probability
127/128 and the donor law with probability 1/128, the single fixed
strength used in E1207. POOL preserves occurrence multiplicities. RECENT
uses one donor. With no eligible donor, use the base law exactly.
All targets, including unseen words, pay their complete normalized
spelling probability before updating the prefix. No fitted rate,
copy label, selection by actual repeat, or knowledge of future words.

Before evaluating effects, require at least 100 positions across ten
groups in each transcription where at least two distinct eligible
spellings occur in the prefix. Preserve all other positions. Primary
effect is POOL minus RECENT in bits per visible line, equally weighted
over physical groups. Require both means above .02 and both lower
limits above zero, plus the same gain over BASE, to favor POOL.
Use the mirror primary contrast and RECENT-over-BASE requirement to
favor RECENT. Both primary intervals inside ±.02 indicate equivalence
at this strength. Otherwise unresolved. Use 2,000 paired PCG64 draws,
seeds 1336000 and 1336001, linear central 95% intervals. Report pooled
scores, support and descriptive older-only target matches. This is a
conditional spelling comparison and does not infer a copying history.

## Source and operating limits

Six SHA histories are unknown within bounded coverage. Manual reconciliation
uses E1165/E1151 and E1317/E1329/E1334. Each phase may read both E1165
TRAIN frames, the E1151 bundle and its corresponding E1317 and E1329
archives once. No original annotation, raw or protected material, image,
external request or nested replay. Source-free checks include exhaustive
word probabilities and independent donor arithmetic. Local CPU, two to
five minutes expected per phase, 480-second and 32 MiB caps. Preserve
failures and retire unused passes. Store only aggregate numeric records.
