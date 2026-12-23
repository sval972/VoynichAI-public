# Can internal doubles exclude a false anonymous profile?

Frozen 16 December 2026 before calculation. Internal practice only. No registration, review or native reading. [Proof, invented tests and limits](../reports/SQUARE_CAPACITY_INVENTED.md).

## Provenance and input

Only the exposed Latin projection in [the earlier protocol](ORDERED_HULL_LATIN.md#exposure-and-first-access), same public-domain edition and overlapping exposures. Use only GEN, EXO and LEV. [Narrow projection](../tools/exposed_latin_hull.py), SHA-256 ea452e0a68769d4552c68edb5e9c530cca13b8b0d557f17316d70035ddebc4c9, verifies prior code and compressed pins before, after projection and after processing. Use its eligible-word normalization verbatim and stop at 1,154, with nested first 315. No earlier jobs or results. No other files supplying data. Compare books and sizes separately.

## Controls before outcomes

[Driver](../tools/square_profile_practice.py). Index the fixed alphabet abcdefgilmnopqrstvxz from zero. A sends i to 19−i. B sends indices 0–3 to a fresh common 20 followed by i and the rest to i. C sends all to five binary digits most significant first. Check the inverse of every planted encoding on every word **before** any capacity computation. Compute exact frequencies f and within-word adjacent-pair counts d by two methods, including all zero rows, weighted by occurrence.

For each book and size enumerate unordered pairs of distinct normalized types in increasing lexicographic order (first type, second type), then classes in increasing index order (first class, second class). Exchange every occurrence of these two classes in these two types only, across all tokens. Each recipient must be absent in its destination. Require equal occurrence-weighted class mass, unequal occurrence-weighted adjacent-pair contributions and no type merger. Start fresh each time. Check the equality pattern of every token, hence all powers, and the full type partition, per-letter frequencies, length and total adjacent-pair count. Keep the first three distinct changed **sorted anonymous profile multisets**, excluding the original. Missing slots stay unavailable out of three. No replacement. Identical controls across channels.

Permute token order and each profile list separately in ascending SHA-256 order of compact ASCII JSON ["square-20261216-v1",label,i], label [book,size,channel] or [that label,offer index from 0]. Commit the entire ordered message by digest before dispatch to a separate process. It receives ciphertext words and unlabeled profile lists alone, no book IDs, correspondence, key or letter names. It applies the same [solver](../tools/square_capacity.py) and [independent verifier](../tools/square_capacity_audit.py) to every list.

## Endpoint and stopping

Compare frequency-only injection and length, raw overlapping square total against total d, and frequency-plus-pairs injection and length. L is the sum of f. Ignore (0,0) obligations. Report Hall shortages, or minimum extra written positions and remaining budget. An extra exclusion must pass both baselines and fail the combined necessary test. A lead requires every true control open, three available negative controls in every 1,154-token book and at least two extra exclusions per book under B at that size. Otherwise park. Show all six settings per book regardless. A survivor may genuinely fit another encoding. No claim about typical language, natural abbreviation or transfer.

One invocation from root after commitment, `python -I -B tools/square_profile_practice.py practice`, exclusive new results/preparation/square_profiles directory. Anonymous aggregates and commitments only. Both processes limited separately to 45 CPU seconds, 90 seconds elapsed, peak 256 MiB. Reader timeout 70 seconds, 8 MiB input and 1 MiB output caps. Stop without retry on a fault, genuine exclusion, mismatch, missing pin or overrun. Invented integration at both sizes with all three changes and a no-change fixture passed under `fixture` (0.23 + 2.28 CPU seconds, peak 31,465,472 bytes). Expected under 20 seconds elapsed, under 3 MiB local output.
