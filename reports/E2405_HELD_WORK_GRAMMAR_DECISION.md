_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2405 decision on historical word grammar

**Closed after independent audit. None of the five generating processes met the nomination rule.** On the four primary full offers containing Naibbe, the slot reader and the character reader both identified it four times. Removing Naibbe from the Virgil offer induced a false self-citation call from the slot reader. Its all-token and unfamiliar-type gains also fell short of the required +0.10 bits per word. Self-citation received one correct full call from the slot reader and three from the adjacent-word comparator. The slot reader identified none of the three source-script conditions on a primary full offer.

Each column below gives correct full calls, wrong full calls, and false calls on true-family-absent offers, respectively. The denominators are four full and four true-absent offers per row. Each also had sixteen offers with a different family removed.

| View | Actual process | Slot reader | Character reader | Adjacent words | Worst all-token / unfamiliar gain, bits per word |
|---|---|---:|---:|---:|---:|
| primary | naibbe | 4 / 0 / 1 | 4 / 0 / 0 | 2 / 0 / 0 | -0.875 / -1.184 |
| primary | timm | 1 / 0 / 0 | 1 / 0 / 0 | 3 / 0 / 0 | -1.943 / -3.864 |
| primary | plain | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 1 / 1 | -2.691 / -3.566 |
| primary | abbreviate | 0 / 0 / 0 | 1 / 0 / 0 | 0 / 1 / 1 | -2.613 / -3.470 |
| primary | delete | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 1 / 1 | -2.633 / -3.488 |
| ranks | naibbe | 3 / 0 / 1 | 4 / 0 / 1 | 2 / 0 / 0 | 0.023 / 0.039 |
| ranks | timm | 2 / 0 / 0 | 3 / 0 / 0 | 3 / 0 / 0 | -0.020 / 0.083 |
| ranks | plain | 0 / 4 / 4 | 0 / 0 / 0 | 0 / 1 / 1 | -1.717 / -2.340 |
| ranks | abbreviate | 0 / 4 / 4 | 0 / 0 / 0 | 0 / 1 / 1 | -1.745 / -2.390 |
| ranks | delete | 0 / 4 / 4 | 0 / 0 / 1 | 0 / 1 / 1 | -1.648 / -2.261 |

## What the four trials compare

Each stage used 1,536 generated words per condition after a 512-word warmup. Both word models saw the same fitting tokens and complete-word escape. The slot classifier used gains relative to character loss and simulated slot-based repeat and near-variant rates. The character comparator used loss levels and its own simulated edge rates. These two design differences limit attribution. The adjacent-word comparator used observed edge rates. The true-absent offers tested refusal. Each historical work occurs in all four roles across folds.

| Fit | Reference | Calibration | Query |
|---|---|---|---|
| Pliny (Latin prose) | Virgil (Latin verse) | Dante (Italian verse) | Manzoni (Italian prose) |
| Virgil (Latin verse) | Dante (Italian verse) | Manzoni (Italian prose) | Pliny (Latin prose) |
| Dante (Italian verse) | Manzoni (Italian prose) | Pliny (Latin prose) | Virgil (Latin verse) |
| Manzoni (Italian prose) | Pliny (Latin prose) | Virgil (Latin verse) | Dante (Italian verse) |

Plain, abbreviated and deletion conditions share the underlying work. The documented er/ur contractions were applied to these texts as a reconstruction. Self-citation uses four archived realizations of a single implementation and initializer. Its work labels designate realization assignments. With four queries, exact one-sided 95% binomial lower bounds for 0, 1, 2, 3 and 4 correct are 0, .013, .098, .249 and .473. Comparisons between readers on these reused works are descriptive.

## Where the readers declined a call

| View | Reader | Calls | Beyond adequacy limit | Lead at most .25 | Missing support |
|---|---|---:|---:|---:|---:|
| primary | slot_gain | 29 | 88 | 3 | 0 |
| primary | char | 32 | 57 | 31 | 0 |
| primary | edges | 40 | 14 | 66 | 0 |
| ranks | slot_gain | 89 | 19 | 12 | 0 |
| ranks | char | 39 | 45 | 36 | 0 |
| ranks | edges | 40 | 14 | 66 | 0 |

The primary and globally renamed calls were byte-identical. The within-book rank view and primary view agreed on 255 of 360 decisions, including shared abstentions. In the rank view, all twelve full offers for the three source-script conditions were called Naibbe by the slot reader. The alphabetical checks establish deterministic relabeling and injectivity. Decisions that changed under the rank convention are recorded individually.

## Which families received wrong calls

Each cell counts calls naming that recipient when another process generated the query, in full / true-absent / other-removed order. The renamed view reproduces the primary table. The case ledger lists every individual error and every abstention reason.

| View | Receiving family | Slot reader | Character reader | Adjacent words |
|---|---|---:|---:|---:|
| primary | naibbe | 0 / 0 / 0 | 0 / 0 / 0 | 3 / 3 / 9 |
| primary | timm | 0 / 1 / 3 | 0 / 0 / 0 | 0 / 0 / 0 |
| primary | plain | 0 / 0 / 0 | 0 / 0 / 1 | 0 / 0 / 0 |
| primary | abbreviate | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| primary | delete | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| ranks | naibbe | 12 / 12 / 36 | 0 / 0 / 0 | 3 / 3 / 9 |
| ranks | timm | 0 / 1 / 3 | 0 / 1 / 0 | 0 / 0 / 0 |
| ranks | plain | 0 / 0 / 0 | 0 / 1 / 1 | 0 / 0 / 0 |
| ranks | abbreviate | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| ranks | delete | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

No family qualified in every view, so there are no nominated-family distance decompositions or confused nominations. Every book's observed all-token and first-unfamiliar losses, repeat and single-edit numerators, edge denominators, and both simulated counts out of 32,768 remain in the audited panels. The call files retain every distance, limit and option for reproducing the reported margins. The audit independently recomputed distances and calls from stored fingerprints. Both fitting and the original custody join were performed by the producer. Audited panels · All 1,080 decisions, incoming errors and view agreement

## Execution and decision


