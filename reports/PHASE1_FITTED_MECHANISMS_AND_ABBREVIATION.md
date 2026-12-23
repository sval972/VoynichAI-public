_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Which generator settings and abbreviation contrasts can transfer?

**5 December 2026.** Two independently identified source switches in Naibbe change a rendered message, but they have very different leverage. On one invented nine-word passage and the same four random seeds, changing deck size altered all four outputs at either segmentation setting. Changing the segmentation setting altered only one of four outputs at either deck size. Three identical outcomes are direct examples where observing the message would leave the two settings indistinguishable. Different outputs under a shared seed do not demonstrate recovery with the seed hidden. The audit reproduced the original adapter exactly at its default. [Source checks and fixtures](../tools/phase1_fitted_setting_support.py) · Receipts

## Proposed fitting bank for the next control tournament

| Generator | Settings with a justified comparison | Information supplied |
|---|---|---|
| Naibbe v2 | Default 78 cards and 17/36; fit the alternatives 52 with 17/36 and 78 with 18/36. Reserve 52 with 18/36 as an unseen combination. Hold the .03 removal rate and retry policy fixed. | Source plaintext, locked six tables, renderer and line policy |
| Timm–Schinner | Default last-group reuse threshold 10; admit 0 and 20 for fitting, 15 as a reserved interpolation. These are experimental settings of the real Java threshold. Eligibility for reuse depends on the preceding operation, so 10 is not a 10% unconditional word-copy rate. | Common initializer, upstream character and ligature rules, external page/paragraph geometry |
| Plain substitution | One documented fixed script and unchanged source word boundaries. Replicate passage and layout draws. Renaming sign labels gives no independent grammatical competitor. | Plaintext, segmentation and transport alphabet |
| Abbreviated script | Keep the two attested er/ur contractions at their original setting. No independent work-specific rate transfers from the source evidence. Compare matched plain and deletion forms on exactly the same input. | Plaintext and segmentation, fixed script, a documented contraction location in the normalized input |
| Coordinate code | Fixed 23-letter coordinate transport. A shuffled input table is a distinct wrong-codebook diagnostic. | Plaintext, segmentation and coordinate alphabet |
| Grille surrogate | Compare the original immediate-repeat-permitting walk with rejection of an immediate repeat. The author describes both operating practices. Preserve fixed stocks, line widths, blank rejection and movement. Rejection samples the next legal placement with the same advance rule; give a stalled draw its own failure status. | Table populations and geometry from the reconstruction; no independent unique historical stochastic table |

The proposed budget per family per rotation is 12 reference simulations, six calibration simulations and ten challenge simulations, with the same stop of 1,200 aggregate process seconds per family per rotation for both reading masks together. Reserve 512 MiB per process and 64 MiB retained output per family/rotation. For three settings use four reference draws each; for two use six each; for one use 12. Partition the 12 into prespecified replicate blocks; average fit statistics by setting before selection. Do not choose the luckiest seed for the fixed generators. Compare with the fixed default using the same simulations and fixed common seeds wherever possible. Calibration and challenge seeds are disjoint. A challenge on an unseen setting receives no reference at that setting. Report attainable settings, actual time and all failures. The historical estimates for E2359 are 20 books at one setting per family and exclude uninstrumented overhead. A monitored full-route dry run and a frozen implementation are needed before B3.


## What fitting changed on short known books

A two-rotation engineering rehearsal used 128 rendered words per book. A candidate chose its setting on the first 64 and had to match the other 64. The source-bearing families used disjoint reference, calibration and challenge works within each rotation. The trial used 412 distinct generated books, with common fixed/fitted references reused where their setting and seed matched. Every book supplied the full 128 words. The two challenge works are Manzoni and Pliny, ten small windows each; the number of independent held works is two. An independent comparison checked all 1,960 recorded full and missing-family calls against their distances, bands and margins. [Frozen design](../experiments/PHASE1_FIT_REHEARSAL.md) · Verification

| Generator | Correct present, fixed / fitted (of 20) | False absent calls, fixed / fitted (of 20) |
|---|---:|---:|
| Naibbe | 19 / 19 | 0 / 4 |
| Self-citation | 8 / 10 | 0 / 0 |
| Grille surrogate | 16 / 18 | 0 / 1 |
| Coordinate | 20 / 20 | 0 / 0 |
| Plain | 0 / 0 | 18 / 18 |
| Abbreviated | 0 / 0 | 18 / 19 |
| Matched deletion, absent-only | — | 0 / 0 |

Fitting gained two present calls for self-citation and two for the grille. It also introduced four false identifications on absent Naibbe trials and one for the absent grille. The fitted reader abstained on all 40 present plain/abbreviated offers. Among the ten default-setting challenges, the fitted option actually selected the generating setting six times for Naibbe, three for self-citation and three for the grille. On the ten repeat-avoiding grille challenges it selected avoidance six times. The held Naibbe deck/segmentation combination and the Java interpolation were outside their fitting grids, so neither could receive exact setting credit. Family recovery and setting recovery are separate outcomes. This short-book comparison supplies no general advantage for fitting. Keep the fixed comparators and absent-family gates in B3. The 27-measure tournament still needs an independently frozen full-route implementation.

## Actual abbreviation versus matched edits

Fontenay contributes 104 originals in 40 dossiers. The French material contributes 14 source IDs in 12 groups within one manuscript. The old archive contains genuine contracted, expanded and sham forms with the same changed sites and edit lengths. The Latin sample exhausts its 40 groups; the French sample represents 12 of 81. All six offers were previously used for a different aggregate statistic. A new conditional ending rule was committed at 38631563f0 before calculation. It predicts the last sign from word length and its predecessor using different dossiers/works for fit and assessment. Independently renaming each alphabet preserved all results. [Frozen comparison](../experiments/PHASE1_ABBREVIATION_PREPARATION.md) · Counts and calls

| Held collection and genuine state | Preceding-sign call, all states offered | Call with the true state absent | Length-only call, present / absent |
|---|---|---|---|
| French genuine | Unchanged | Unchanged | Abstain / abstain |
| French sham | Genuine | Genuine | Abstain / abstain |
| French unchanged | Unchanged | Abstain | Unchanged / abstain |
| Latin genuine | Sham | Sham | Abstain / abstain |
| Latin sham | Abstain | Abstain | Abstain / abstain |
| Latin unchanged | Unchanged | Genuine | Unchanged / abstain |

Across six complete offers the context reader made two correct calls, three wrong calls and one abstention. On six absent offers it made four false calls. Both correct calls identified exact unchanged controls. The length-only reader identified both unchanged offers and abstained on the other four and on every absent offer. The two methods had the same group exposure in each case. A single French group contributes 1/12 of the group-weighted mean and a Latin dossier 1/40.

The French genuine change in predictive gain was .093 bits per eligible running word but only .004 on first unfamiliar spellings, versus .155 and .298 for its sham. Latin genuine changes were .168 and .162, versus .562 and .680 for its sham. Absolute sizes transfer badly between collections. The authentic written stream also has 33 Latin and 26 French private sign types absent from its paired expansion; the sham draws replacements from expanded letters. Even a future successful inventory classifier could exploit how the sham alphabet is chosen. The present rule offers no transferable identification of abbreviation to B3. Carry the plain/abbreviated ambiguity forward without promoting this feature.

## Independent check of which candidate accepted the wrong book

On the two released short-book rotations the four Naibbe-removed errors all selected the grille. In the affected Pliny rotation, fitting **tightened** the grille cutoff from 0.2086 to 0.1970. All four fitted distances passed both cutoffs. The grille-removed error selected self-citation because its lead crossed the required 0.05. Its own cutoff also tightened. The table gives dimensionless distances and the lead over the runner-up. Replicates are zero-based. All four crossed calls for every offer and full-precision changes

| Pliny query | Replicate | Fitted recipient | Fixed distance | Fitted distance | Fixed cutoff | Fitted cutoff | Fitted lead |
|---|---:|---|---:|---:|---:|---:|---:|
| Naibbe absent | 1 | Grille | .2188 | .1902 | .2086 | .1970 | .0750 |
| Naibbe absent | 3 | Grille | .2215 | .1911 | .2086 | .1970 | .0707 |
| Naibbe absent | 4 | Grille | .2107 | .1817 | .2086 | .1970 | .0613 |
| Naibbe absent | 5 | Grille | .2275 | .1898 | .2086 | .1970 | .0817 |
| Grille absent | 6 | Self-citation | .2279 | .2281 | .2517 | .2480 | .0578 |

Five newly correct full offers also passed both bands. They were Manzoni self-citation replicate 3 (distance .1959, fitted cutoff .3123, lead .0526), Pliny self-citation replicates 4 and 7 (.1579/.2480/.0718 and .1733/.2480/.0926), and Pliny grille replicates 8 and 9 (.1204/.1970/.0778 and .1430/.1970/.0551). Manzoni self-citation replicate 4 lost its correct call when its lead fell from .0551 to .0210. Those changes explain the two net gains for each family. No widened recipient band explains any of the five specified false admissions. The additional two-band test therefore fails its admission condition. Retain the fixed baseline and neutral priorities. Dante and Virgil remain available for separate work. [Crossed-distance replay](../tools/phase1_band_cross.py)
