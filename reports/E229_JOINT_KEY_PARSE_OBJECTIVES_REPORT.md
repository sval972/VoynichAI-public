# E229 — Joint key and grouping uncertainty: two exact objectives

2026-10-04. Six mathematical gates **{'all_literal_key_parse_fields': True, 'independent_swap_trajectories': True, 'shape_invariance': True, 'stream_reset_and_empty_fixtures': True, 'zero_and_tie_retention': True, 'mass_bestpath_distinction': True}**; joint **True**. Source-free artificial control, no known plaintext or language-recovery claim.

## Question and construction

The prototype jointly relabels an ambiguous component codebook and retains all grouping/channel paths. Three letter-labels permit exhaustive enumeration of every6-key permutation. Separate messages reset context. ObjectiveA multiplies per-message TOTALpathmass; objectiveB multiplies per-message MAXsinglepathscore. Both are artificial component/context objectives, excluding finite-deck/code-choice/rejection probabilities; neither solves maximum combined-plaintext mode or makes a semantic posterior claim.

Exactly115requests (99single-message/16two-message), three fixed arbitrarypositive score profiles, two context orders and three spacing-loss rates yield2070instances. Each scoresall6keys and runsstrictswap search fromeach6keys underbothobjectives, cap20. The c-favored profile is a registered reflection of the a-favored profile, not an independent language. Empty messages contribute1; unreadable cases have0score underallkeys, preserve no answer and no undefined ratio. No token deletion or across-message context.

## Results and independent audit

All46fixtures pass. Independent literal whole-path enumeration/full-character scoring reproduces **12,420key evaluations**, **14,148individual graph records**, **80,496positive paths**. Independent neighbor selection/strict trajectories reproduce **24,840searches**, **34,634trajectory points**, **103,902proposal evaluations**, every endpoint and exhaustive global-optimum set. Oracle imports neither production key nor graph kernel. Allsixgatespass, including shapeinvariance/streamreset/zero/tie retention.

| Order | Objective | Single-start endpoints below global best | Instances with tied global key sets |
|---|---|---:|---:|
| 2 | total_mass | 64 | 717 |
| 2 | best_path_product | 72 | 777 |
| 3 | total_mass | 108 | 717 |
| 3 | best_path_product | 100 | 787 |

The objectives have different maximizing key sets in **316 of2070instances**. Totalmass exceeds bestpathproduct in **7056 of12420evaluations**; **1368 of4140instance-objective pairs** are zero/unreadable. These are exact constructed/dependent counts, not statistical significance, real-language frequencies or decipherment progress. The reported single-start misses remain; mathematical correctness does not require the greedy optimizer to reach a global optimum.

Starting from all6keys includes a global optimum by construction, so selecting the best of those starts is not evidence that a23-letter key can be practically recovered. Arbitrarily favored toyletters supply no semantic truth or hidden-language test.

Guarded primary **16.57s**, audit **47.60s**, no physical storage events, prior source seals exact. E227unchanged; E228outcomes didnot select this design. No corpus/native/CAL/FINAL/GPU/Azure/reset/download/publication/contact.

## Next step

Qualify an exact reachable-history parser to make larger jointsearch affordable. Then separately register an unknown-key actual-cipher known-answer benchmark with explicit search budget, selected objective, equal starts, source/key provenance and false-positive controls. Preserve objective/global-search failures; no native automatic application.

## Plain-language explanation

**Question.** When both the key and character grouping are uncertain, does counting all possible reading paths give the same answer as choosing one best path?

**Approach.** We used tiny invented examples where we can check every key and every reading, then checked the search against that complete list.

**Findings.** The two approaches prefer different key sets in316conditions, and some searches get stuck below the best score. Every calculation matches the exhaustive check.

**Limitations.** These examples prove how our calculator behaves, not how Voynich was written. Trying every tiny key also makes this much easier than a real alphabet.

**Next step.** Make exact parsing cheaper and test joint recovery on encrypted practice passages with known original text.

[Protocol](../experiments/E229_joint_key_parse_protocol_v1.md), [summary](../results/E229/v1/summary.json), [audit](../results/E229/v1/validation.json).
