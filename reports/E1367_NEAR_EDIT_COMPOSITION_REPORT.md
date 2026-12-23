# E1367 — One-edit neighbors under fixed local composition

4 November 2026, cycle 59 block 2. UNRESOLVED. Independent audit passed.

## Plain-language account

We asked whether neighboring Voynich words differ by a single edit more often than a reference that keeps each line's short glyph-pattern counts. The reference used 39 existing sets of sampled lines per transcription. We counted substitutions, insertions and deletions of one glyph and kept exact repeats separate. We also asked how many one-edit neighbors each line would be expected to have if its own words were shuffled among positions of the same length.

The reference samples had fewer one-edit neighbors in both transcriptions. Their word inventories also offered fewer chances for those neighbors. After accounting for the words available on each line, the extra adjacency in ZL exceeded its reference range, while IT stayed inside. The two views therefore do not clear the preset joint rule for an adjacency effect beyond the supplied composition and line inventories.

Next check whether the missing opportunities arise because the sampled word pool for an entire manuscript group has fewer related words, or because the reference puts those words on different lines. This would separate two targets for a production model.

## Frozen results

Rates per 1,000 adjacent pairs after omitting the first word of each line, with equal physical-group weight. Reference columns give medians and central 95% ranges across 39 cohorts.

| Measure | ZL actual | ZL reference | IT actual | IT reference |
|---|---:|---:|---:|---:|
| One-edit adjacency | 44.701 | 30.955 [26.653, 38.685] | 45.305 | 36.285 [31.509, 41.059] |
| Expected from each line's length-matched inventory | 43.505 | 34.697 [29.837, 41.541] | 46.162 | 38.004 [35.018, 43.209] |
| Adjacency minus inventory expectation | +1.196 | −3.447 [−7.573, .361] | −.857 | −1.421 [−4.270, 1.330] |

The registered residual differs from its median by +4.643 in ZL and +.564 in IT. Both support gates passed. The observed raw and inventory rates exceed both reference envelopes, as descriptive findings. All 4,318 ZL and 11,101 IT tail adjacencies remain in the denominators.

## Verification and limits

The producer used a direct one-edit matcher and the auditor computed edit distance by dynamic programming. They independently counted labeled donor pairs and checked the exact length-slot expectation against exhaustive invented permutations. Both verified all 2,257 original line identities, 88,023 sampled lines, fold seeds and supplied transition counts. Their numeric output hashes match. All 784 passes are closed under freeze `b2de86f743`. Production took 15.81 seconds and audit 19.10 seconds. No new sampled lines were produced.

This is a conditional comparison in related, reused TRAIN transcriptions. Supplying local composition and inventory leaves their causes unknown. One edit is measured in transcription units and can reflect ordinary word structure or transcription choices as well as copying. The result falls below the intermediate-breakthrough standard.
