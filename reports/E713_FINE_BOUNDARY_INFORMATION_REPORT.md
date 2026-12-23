_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E713 — Specific neighboring endpoints retain ordering information

Completed 16 October 2026. Strict TRAIN development only. No decipherment,
language identification, meanings, sounds or recovered manuscript key.

## Plain-language explanation

**Question.** E712 found that the broad meeting of ending-style and beginning-
style symbols mostly follows from which words a line contains. Are the
relationships between particular symbols also explained that way?

**Approach.** Shuffle complete words within each original line 1,024 times,
then repeat while preserving the line's first and last words. Measure how much
knowing a word's final symbol tells us about the next word's initial symbol.
Keep both transcriptions and both symbol conventions, without changing words.

**Finding.** The finer association remains much stronger in the actual order.
Across the fixed views, observed-minus-reference information is about
0.17–0.20 bits per boundary. Keeping the endpoint words fixed barely reduces
that difference. Much of it distinguishes particular symbols within the same
broad beginning/ending category. A rule that merely alternates broad symbol
categories would therefore miss this measured property.

**Significance.** This strengthens an earlier project observation under a new,
whole-word reference. It gives proposed writing models a more precise target.
The broad high boundary rate and the detailed ordering information answer
different questions; E712 and E713 do not contradict one another.

**Limitations.** The views overlap, the training pages have been studied
repeatedly, and no new independent manuscript validation was opened. Ordering
could reflect spelling, notation, layout, copying constraints or meaningful
language. This result does not tell us which explanation is right or how to
translate a word. It is not a new discovery of grammar or a novelty claim.

**Next step.** Close this permutation grid. Preserve the stronger diagnostic
for future explicit mechanism proposals, rather than tune thresholds or add
draws to obtain a smaller tail number. Return to independent historical and
image/text association evidence needed to constrain actual readings.

## Frozen design and scope

The [prospective protocol](../experiments/E713_FINE_BOUNDARY_INFORMATION_PROTOCOL.md)
fixes eight E712 strict TRAIN configurations and two reference modes. Each
mode has exactly 1,024 independently seeded draws. The classes, words, original
locus boundaries, representations, memberships and source versions are
unchanged. E030's strict policy still excludes uncertain/ineligible lines.
No main validation/final text, new source, threshold, favorable pair, corpus
repair or external native aggregate calibration enters this experiment.

The alphabet includes every unit in the frozen configuration's preference
table, including units with zero observed boundary rows/columns. This allows
all endpoint pairs that a valid whole-word reordering can introduce; zero
padding does not change observed information. Word occurrences, including
duplicates, are shuffled as distinct indices. Lines are never concatenated.
All indices/seeds, source pointers, sparse matrices and order hashes make
every draw reproducible under the retained runtime version.

## Primary descriptive information results

All values are finite plug-in bits per within-line word boundary. Within-class
means I(X;Y|C,D), where C/D are the fixed START/END/NEUTRAL categories. It is
not total-minus-coarse, which also includes two mixed terms.

| Configuration | Reference | Total observed | Total reference mean | Total excess | Within-class observed | Within-class reference mean | Within-class excess |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL / native / EVA | FREE | 0.209049 | 0.037013 | 0.172035 | 0.186618 | 0.028852 | 0.157766 |
| ZL / native / EVA | FIXED_EDGE | 0.209049 | 0.038021 | 0.171028 | 0.186618 | 0.029842 | 0.156776 |
| ZL / native / STA | FREE | 0.236521 | 0.060318 | 0.176203 | 0.201491 | 0.047094 | 0.154397 |
| ZL / native / STA | FIXED_EDGE | 0.236521 | 0.062225 | 0.174296 | 0.201491 | 0.049083 | 0.152408 |
| ZL / witness_matched / EVA | FREE | 0.209367 | 0.036843 | 0.172523 | 0.186777 | 0.028793 | 0.157984 |
| ZL / witness_matched / EVA | FIXED_EDGE | 0.209367 | 0.037935 | 0.171432 | 0.186777 | 0.029775 | 0.157002 |
| ZL / witness_matched / STA | FREE | 0.237621 | 0.060598 | 0.177023 | 0.202366 | 0.047214 | 0.155152 |
| ZL / witness_matched / STA | FIXED_EDGE | 0.237621 | 0.062524 | 0.175097 | 0.202366 | 0.049213 | 0.153152 |
| IT / native / EVA | FREE | 0.208024 | 0.019231 | 0.188793 | 0.186737 | 0.015222 | 0.171515 |
| IT / native / EVA | FIXED_EDGE | 0.208024 | 0.021291 | 0.186733 | 0.186737 | 0.016996 | 0.169741 |
| IT / native / STA | FREE | 0.230324 | 0.034507 | 0.195817 | 0.194029 | 0.027402 | 0.166627 |
| IT / native / STA | FIXED_EDGE | 0.230324 | 0.037161 | 0.193163 | 0.194029 | 0.029491 | 0.164538 |
| IT / witness_matched / EVA | FREE | 0.210728 | 0.034722 | 0.176006 | 0.192958 | 0.029608 | 0.163349 |
| IT / witness_matched / EVA | FIXED_EDGE | 0.210728 | 0.036407 | 0.174321 | 0.192958 | 0.031209 | 0.161748 |
| IT / witness_matched / STA | FREE | 0.240147 | 0.059057 | 0.181090 | 0.200966 | 0.046725 | 0.154241 |
| IT / witness_matched / STA | FIXED_EDGE | 0.240147 | 0.061818 | 0.178329 | 0.200966 | 0.049245 | 0.151721 |

For both primary terms in every cell, none of the 1,024 reference draws reaches
the observed value, even allowing the frozen conservative 1e-11 tie tolerance.
The descriptive upper rank is therefore 1/1025, not zero. This is a finite,
resolution-limited conditional reference result. It is not a population
error rate, calibrated language probability, family rejection, or sixteen
independent manuscript replications. All other terms and both reference
distributions remain visible in the appendix, including their less extreme
or small excesses. No cutoff-based historical claim was registered.

## Expected tables and nonlinear information

The expected pair counts under each reference were also calculated exactly
and verified by independently enumerating distinct occurrence pairs. The
information of this average table differs from mean information of the
individual draws. The former must not replace the latter as a finite-sample
reference correction. Exact rational counts and scaling factors are retained.

| Configuration / reference | MI of expected table | Mean MI across draws |
|---|---:|---:|
| ZL / native / EVA / FREE | 0.014657 | 0.037013 |
| ZL / native / EVA / FIXED_EDGE | 0.019167 | 0.038021 |
| ZL / native / STA / FREE | 0.022313 | 0.060318 |
| ZL / native / STA / FIXED_EDGE | 0.029272 | 0.062225 |
| ZL / witness_matched / EVA / FREE | 0.014705 | 0.036843 |
| ZL / witness_matched / EVA / FIXED_EDGE | 0.019286 | 0.037935 |
| ZL / witness_matched / STA / FREE | 0.022476 | 0.060598 |
| ZL / witness_matched / STA / FIXED_EDGE | 0.029542 | 0.062524 |
| IT / native / EVA / FREE | 0.008393 | 0.019231 |
| IT / native / EVA / FIXED_EDGE | 0.011638 | 0.021291 |
| IT / native / STA / FREE | 0.013368 | 0.034507 |
| IT / native / STA / FIXED_EDGE | 0.017682 | 0.037161 |
| IT / witness_matched / EVA / FREE | 0.013713 | 0.034722 |
| IT / witness_matched / EVA / FIXED_EDGE | 0.018474 | 0.036407 |
| IT / witness_matched / STA / FREE | 0.021767 | 0.059057 |
| IT / witness_matched / STA / FIXED_EDGE | 0.029055 | 0.061818 |

The expected table incorporates line-inventory mixtures and, for FIXED_EDGE,
the two preserved endpoint roles. Its own information is not a historical
production model. The observed-minus-reference-mean values above do not
automatically remove every possible sampling or representation bias.

## Correctness and preservation

All 14 source-free fixtures passed, including exact small permutation tables,
duplicate occurrences, zero/one/two-word cases, fixed endpoints, nonlinear
information and conservative tie ranks. The independent audit rebuilt all
16,384 draws and 113,324,032 boundary events, checked every occurrence-order
hash and complete sparse count table, and independently checked every
information term by entropy identities. Exact expected-table comparisons
passed; maximum information disagreement was 1.20e-14 bits, below the fixed
1e-11 tolerance. Every summary and sample quantile was reproduced.

Production guard: 205.888 seconds. Independent audit guard: 248.867 seconds.
seed or time-cap extension, GPU, Azure, installation, source download, reset,
contact or publication was needed. All raw draws, exact tables, summaries,
runtime provenance, code/input/output/audit freezes remain inside the project.
The report manifest freshly checks this checkpoint and frozen bindings, while
linking older manifests without a fresh check of every historical byte.

## Research decision

E010's older column-shuffle result remains intact. This new result shows the
same broad ordering signal survives consistent whole-word permutations and
fixed line endpoints. E107/E108's closed q/y predictor/generator comparison
also remains intact; do not reopen that tuning grid or declare a new language
test from the current measurements. A later mechanism should predict finer
symbol identity relationships as well as broad beginning/ending preferences.
No additional generic permutation or parameter sweep is justified now.

The immediate independent-evidence route is the bounded Egerton747 metadata/
caption-control work (LR093–094). A source-bound, uncertain physical caption
must remain distinct from a modern species name and any Voynich association.
The goal remains an independently predictive reading, not statistical fit alone.

## Complete term appendix

This appendix shows the same registered measurements for every term and cell,
without selecting favorable outcomes. Quantiles describe reference draws,
not uncertainty about the historical writing process. Unrounded evidence is
in results/E713/v1/summaries.json and the per-mode replicate archives.

| Configuration / reference | Term | Observed | Reference mean | q2.5% | Median | q97.5% | Excess | Upper rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ZL / native / EVA / FREE | total | 0.209049 | 0.037013 | 0.031412 | 0.036931 | 0.043433 | 0.172035 | 1/1025 |
| ZL / native / EVA / FREE | coarse | 0.000833 | 0.000674 | 0.000033 | 0.000527 | 0.001949 | 0.000159 | 313/1025 |
| ZL / native / EVA / FREE | mixed_x_to_D_given_C | 0.013783 | 0.003453 | 0.001884 | 0.003391 | 0.005414 | 0.010330 | 1/1025 |
| ZL / native / EVA / FREE | mixed_C_to_y_given_D | 0.007815 | 0.004033 | 0.002198 | 0.003964 | 0.006262 | 0.003781 | 3/1025 |
| ZL / native / EVA / FREE | within_fixed_classes | 0.186618 | 0.028852 | 0.023719 | 0.028744 | 0.034541 | 0.157766 | 1/1025 |
| ZL / native / EVA / FREE | residual | 0.208216 | 0.036339 | 0.030693 | 0.036206 | 0.042732 | 0.171877 | 1/1025 |
| ZL / native / EVA / FREE | chain_sum | 0.209049 | 0.037013 | 0.031412 | 0.036931 | 0.043433 | 0.172035 | 1/1025 |
| ZL / native / EVA / FIXED_EDGE | total | 0.209049 | 0.038021 | 0.032295 | 0.037903 | 0.044334 | 0.171028 | 1/1025 |
| ZL / native / EVA / FIXED_EDGE | coarse | 0.000833 | 0.000763 | 0.000039 | 0.000650 | 0.002091 | 0.000070 | 372/1025 |
| ZL / native / EVA / FIXED_EDGE | mixed_x_to_D_given_C | 0.013783 | 0.003522 | 0.001858 | 0.003470 | 0.005643 | 0.010261 | 1/1025 |
| ZL / native / EVA / FIXED_EDGE | mixed_C_to_y_given_D | 0.007815 | 0.003894 | 0.002212 | 0.003805 | 0.006066 | 0.003921 | 1/1025 |
| ZL / native / EVA / FIXED_EDGE | within_fixed_classes | 0.186618 | 0.029842 | 0.024474 | 0.029748 | 0.035524 | 0.156776 | 1/1025 |
| ZL / native / EVA / FIXED_EDGE | residual | 0.208216 | 0.037258 | 0.031488 | 0.037157 | 0.043292 | 0.170958 | 1/1025 |
| ZL / native / EVA / FIXED_EDGE | chain_sum | 0.209049 | 0.038021 | 0.032295 | 0.037903 | 0.044334 | 0.171028 | 1/1025 |
| ZL / native / STA / FREE | total | 0.236521 | 0.060318 | 0.052267 | 0.060207 | 0.068198 | 0.176203 | 1/1025 |
| ZL / native / STA / FREE | coarse | 0.001792 | 0.000599 | 0.000074 | 0.000506 | 0.001641 | 0.001193 | 16/1025 |
| ZL / native / STA / FREE | mixed_x_to_D_given_C | 0.015368 | 0.006153 | 0.003932 | 0.006098 | 0.008729 | 0.009215 | 1/1025 |
| ZL / native / STA / FREE | mixed_C_to_y_given_D | 0.017869 | 0.006472 | 0.003692 | 0.006394 | 0.009615 | 0.011397 | 1/1025 |
| ZL / native / STA / FREE | within_fixed_classes | 0.201491 | 0.047094 | 0.040473 | 0.047037 | 0.054355 | 0.154397 | 1/1025 |
| ZL / native / STA / FREE | residual | 0.234728 | 0.059719 | 0.051595 | 0.059555 | 0.067722 | 0.175009 | 1/1025 |
| ZL / native / STA / FREE | chain_sum | 0.236521 | 0.060318 | 0.052267 | 0.060207 | 0.068198 | 0.176203 | 1/1025 |
| ZL / native / STA / FIXED_EDGE | total | 0.236521 | 0.062225 | 0.055102 | 0.062091 | 0.069821 | 0.174296 | 1/1025 |
| ZL / native / STA / FIXED_EDGE | coarse | 0.001792 | 0.000779 | 0.000123 | 0.000667 | 0.002058 | 0.001013 | 47/1025 |
| ZL / native / STA / FIXED_EDGE | mixed_x_to_D_given_C | 0.015368 | 0.006139 | 0.004016 | 0.006007 | 0.008716 | 0.009229 | 1/1025 |
| ZL / native / STA / FIXED_EDGE | mixed_C_to_y_given_D | 0.017869 | 0.006223 | 0.003985 | 0.006095 | 0.009060 | 0.011646 | 1/1025 |
| ZL / native / STA / FIXED_EDGE | within_fixed_classes | 0.201491 | 0.049083 | 0.042858 | 0.048947 | 0.055770 | 0.152408 | 1/1025 |
| ZL / native / STA / FIXED_EDGE | residual | 0.234728 | 0.061446 | 0.054436 | 0.061285 | 0.068594 | 0.173283 | 1/1025 |
| ZL / native / STA / FIXED_EDGE | chain_sum | 0.236521 | 0.062225 | 0.055102 | 0.062091 | 0.069821 | 0.174296 | 1/1025 |
| ZL / witness_matched / EVA / FREE | total | 0.209367 | 0.036843 | 0.030679 | 0.036826 | 0.043332 | 0.172523 | 1/1025 |
| ZL / witness_matched / EVA / FREE | coarse | 0.000813 | 0.000681 | 0.000048 | 0.000533 | 0.001892 | 0.000131 | 305/1025 |
| ZL / witness_matched / EVA / FREE | mixed_x_to_D_given_C | 0.013991 | 0.003456 | 0.001932 | 0.003405 | 0.005211 | 0.010534 | 1/1025 |
| ZL / witness_matched / EVA / FREE | mixed_C_to_y_given_D | 0.007786 | 0.003912 | 0.002152 | 0.003838 | 0.006249 | 0.003874 | 1/1025 |
| ZL / witness_matched / EVA / FREE | within_fixed_classes | 0.186777 | 0.028793 | 0.023310 | 0.028696 | 0.034671 | 0.157984 | 1/1025 |
| ZL / witness_matched / EVA / FREE | residual | 0.208554 | 0.036162 | 0.030110 | 0.036095 | 0.042522 | 0.172392 | 1/1025 |
| ZL / witness_matched / EVA / FREE | chain_sum | 0.209367 | 0.036843 | 0.030679 | 0.036826 | 0.043332 | 0.172523 | 1/1025 |
| ZL / witness_matched / EVA / FIXED_EDGE | total | 0.209367 | 0.037935 | 0.032162 | 0.037904 | 0.044373 | 0.171432 | 1/1025 |
| ZL / witness_matched / EVA / FIXED_EDGE | coarse | 0.000813 | 0.000750 | 0.000034 | 0.000590 | 0.002243 | 0.000063 | 367/1025 |
| ZL / witness_matched / EVA / FIXED_EDGE | mixed_x_to_D_given_C | 0.013991 | 0.003555 | 0.001767 | 0.003499 | 0.005809 | 0.010435 | 1/1025 |
| ZL / witness_matched / EVA / FIXED_EDGE | mixed_C_to_y_given_D | 0.007786 | 0.003854 | 0.002176 | 0.003762 | 0.006125 | 0.003932 | 5/1025 |
| ZL / witness_matched / EVA / FIXED_EDGE | within_fixed_classes | 0.186777 | 0.029775 | 0.024414 | 0.029705 | 0.035515 | 0.157002 | 1/1025 |
| ZL / witness_matched / EVA / FIXED_EDGE | residual | 0.208554 | 0.037185 | 0.031413 | 0.037083 | 0.043664 | 0.171369 | 1/1025 |
| ZL / witness_matched / EVA / FIXED_EDGE | chain_sum | 0.209367 | 0.037935 | 0.032162 | 0.037904 | 0.044373 | 0.171432 | 1/1025 |
| ZL / witness_matched / STA / FREE | total | 0.237621 | 0.060598 | 0.053146 | 0.060535 | 0.068522 | 0.177023 | 1/1025 |
| ZL / witness_matched / STA / FREE | coarse | 0.001791 | 0.000616 | 0.000078 | 0.000518 | 0.001675 | 0.001174 | 17/1025 |
| ZL / witness_matched / STA / FREE | mixed_x_to_D_given_C | 0.015474 | 0.006194 | 0.004032 | 0.006132 | 0.008891 | 0.009280 | 1/1025 |
| ZL / witness_matched / STA / FREE | mixed_C_to_y_given_D | 0.017990 | 0.006574 | 0.004077 | 0.006477 | 0.009675 | 0.011416 | 1/1025 |
| ZL / witness_matched / STA / FREE | within_fixed_classes | 0.202366 | 0.047214 | 0.040703 | 0.047150 | 0.054094 | 0.155152 | 1/1025 |
| ZL / witness_matched / STA / FREE | residual | 0.235830 | 0.059982 | 0.052707 | 0.060025 | 0.067906 | 0.175849 | 1/1025 |
| ZL / witness_matched / STA / FREE | chain_sum | 0.237621 | 0.060598 | 0.053146 | 0.060535 | 0.068522 | 0.177023 | 1/1025 |
| ZL / witness_matched / STA / FIXED_EDGE | total | 0.237621 | 0.062524 | 0.054923 | 0.062439 | 0.070064 | 0.175097 | 1/1025 |
| ZL / witness_matched / STA / FIXED_EDGE | coarse | 0.001791 | 0.000797 | 0.000113 | 0.000700 | 0.002025 | 0.000994 | 48/1025 |
| ZL / witness_matched / STA / FIXED_EDGE | mixed_x_to_D_given_C | 0.015474 | 0.006127 | 0.003840 | 0.006077 | 0.008808 | 0.009347 | 1/1025 |
| ZL / witness_matched / STA / FIXED_EDGE | mixed_C_to_y_given_D | 0.017990 | 0.006387 | 0.004053 | 0.006293 | 0.009304 | 0.011603 | 1/1025 |
| ZL / witness_matched / STA / FIXED_EDGE | within_fixed_classes | 0.202366 | 0.049213 | 0.042603 | 0.049080 | 0.056038 | 0.153152 | 1/1025 |
| ZL / witness_matched / STA / FIXED_EDGE | residual | 0.235830 | 0.061727 | 0.054090 | 0.061647 | 0.069240 | 0.174103 | 1/1025 |
| ZL / witness_matched / STA / FIXED_EDGE | chain_sum | 0.237621 | 0.062524 | 0.054923 | 0.062439 | 0.070064 | 0.175097 | 1/1025 |
| IT / native / EVA / FREE | total | 0.208024 | 0.019231 | 0.016255 | 0.019208 | 0.022275 | 0.188793 | 1/1025 |
| IT / native / EVA / FREE | coarse | 0.001406 | 0.000305 | 0.000033 | 0.000254 | 0.000851 | 0.001102 | 4/1025 |
| IT / native / EVA / FREE | mixed_x_to_D_given_C | 0.010774 | 0.001563 | 0.000849 | 0.001524 | 0.002532 | 0.009211 | 1/1025 |
| IT / native / EVA / FREE | mixed_C_to_y_given_D | 0.009106 | 0.002140 | 0.001192 | 0.002102 | 0.003305 | 0.006966 | 1/1025 |
| IT / native / EVA / FREE | within_fixed_classes | 0.186737 | 0.015222 | 0.012742 | 0.015203 | 0.017888 | 0.171515 | 1/1025 |
| IT / native / EVA / FREE | residual | 0.206617 | 0.018926 | 0.015862 | 0.018890 | 0.021991 | 0.187691 | 1/1025 |
| IT / native / EVA / FREE | chain_sum | 0.208024 | 0.019231 | 0.016255 | 0.019208 | 0.022275 | 0.188793 | 1/1025 |
| IT / native / EVA / FIXED_EDGE | total | 0.208024 | 0.021291 | 0.018313 | 0.021255 | 0.024756 | 0.186733 | 1/1025 |
| IT / native / EVA / FIXED_EDGE | coarse | 0.001406 | 0.000368 | 0.000045 | 0.000299 | 0.000975 | 0.001039 | 4/1025 |
| IT / native / EVA / FIXED_EDGE | mixed_x_to_D_given_C | 0.010774 | 0.001831 | 0.001050 | 0.001794 | 0.002807 | 0.008943 | 1/1025 |
| IT / native / EVA / FIXED_EDGE | mixed_C_to_y_given_D | 0.009106 | 0.002097 | 0.001232 | 0.002032 | 0.003249 | 0.007009 | 1/1025 |
| IT / native / EVA / FIXED_EDGE | within_fixed_classes | 0.186737 | 0.016996 | 0.014203 | 0.016963 | 0.019988 | 0.169741 | 1/1025 |
| IT / native / EVA / FIXED_EDGE | residual | 0.206617 | 0.020923 | 0.017984 | 0.020905 | 0.024388 | 0.185694 | 1/1025 |
| IT / native / EVA / FIXED_EDGE | chain_sum | 0.208024 | 0.021291 | 0.018313 | 0.021255 | 0.024756 | 0.186733 | 1/1025 |
| IT / native / STA / FREE | total | 0.230324 | 0.034507 | 0.030696 | 0.034508 | 0.038223 | 0.195817 | 1/1025 |
| IT / native / STA / FREE | coarse | 0.002941 | 0.000250 | 0.000032 | 0.000208 | 0.000710 | 0.002691 | 1/1025 |
| IT / native / STA / FREE | mixed_x_to_D_given_C | 0.013106 | 0.002822 | 0.001864 | 0.002814 | 0.004029 | 0.010284 | 1/1025 |
| IT / native / STA / FREE | mixed_C_to_y_given_D | 0.020248 | 0.004033 | 0.002683 | 0.003991 | 0.005567 | 0.016215 | 1/1025 |
| IT / native / STA / FREE | within_fixed_classes | 0.194029 | 0.027402 | 0.024038 | 0.027350 | 0.030824 | 0.166627 | 1/1025 |
| IT / native / STA / FREE | residual | 0.227383 | 0.034257 | 0.030424 | 0.034261 | 0.037994 | 0.193126 | 1/1025 |
| IT / native / STA / FREE | chain_sum | 0.230324 | 0.034507 | 0.030696 | 0.034508 | 0.038223 | 0.195817 | 1/1025 |
| IT / native / STA / FIXED_EDGE | total | 0.230324 | 0.037161 | 0.033585 | 0.037114 | 0.041104 | 0.193163 | 1/1025 |
| IT / native / STA / FIXED_EDGE | coarse | 0.002941 | 0.000386 | 0.000067 | 0.000337 | 0.000944 | 0.002555 | 1/1025 |
| IT / native / STA / FIXED_EDGE | mixed_x_to_D_given_C | 0.013106 | 0.003284 | 0.002251 | 0.003264 | 0.004566 | 0.009822 | 1/1025 |
| IT / native / STA / FIXED_EDGE | mixed_C_to_y_given_D | 0.020248 | 0.004000 | 0.002693 | 0.003970 | 0.005452 | 0.016248 | 1/1025 |
| IT / native / STA / FIXED_EDGE | within_fixed_classes | 0.194029 | 0.029491 | 0.026187 | 0.029446 | 0.033084 | 0.164538 | 1/1025 |
| IT / native / STA / FIXED_EDGE | residual | 0.227383 | 0.036775 | 0.033098 | 0.036719 | 0.040749 | 0.190608 | 1/1025 |
| IT / native / STA / FIXED_EDGE | chain_sum | 0.230324 | 0.037161 | 0.033585 | 0.037114 | 0.041104 | 0.193163 | 1/1025 |
| IT / witness_matched / EVA / FREE | total | 0.210728 | 0.034722 | 0.028985 | 0.034597 | 0.040878 | 0.176006 | 1/1025 |
| IT / witness_matched / EVA / FREE | coarse | 0.000259 | 0.000133 | 0.000000 | 0.000063 | 0.000678 | 0.000126 | 172/1025 |
| IT / witness_matched / EVA / FREE | mixed_x_to_D_given_C | 0.011355 | 0.002158 | 0.001105 | 0.002059 | 0.003688 | 0.009197 | 1/1025 |
| IT / witness_matched / EVA / FREE | mixed_C_to_y_given_D | 0.006157 | 0.002822 | 0.001232 | 0.002759 | 0.005010 | 0.003335 | 5/1025 |
| IT / witness_matched / EVA / FREE | within_fixed_classes | 0.192958 | 0.029608 | 0.024253 | 0.029432 | 0.035226 | 0.163349 | 1/1025 |
| IT / witness_matched / EVA / FREE | residual | 0.210469 | 0.034588 | 0.028815 | 0.034441 | 0.040856 | 0.175881 | 1/1025 |
| IT / witness_matched / EVA / FREE | chain_sum | 0.210728 | 0.034722 | 0.028985 | 0.034597 | 0.040878 | 0.176006 | 1/1025 |
| IT / witness_matched / EVA / FIXED_EDGE | total | 0.210728 | 0.036407 | 0.030524 | 0.036214 | 0.042588 | 0.174321 | 1/1025 |
| IT / witness_matched / EVA / FIXED_EDGE | coarse | 0.000259 | 0.000169 | 0.000000 | 0.000088 | 0.000736 | 0.000090 | 249/1025 |
| IT / witness_matched / EVA / FIXED_EDGE | mixed_x_to_D_given_C | 0.011355 | 0.002441 | 0.001091 | 0.002345 | 0.004326 | 0.008913 | 1/1025 |
| IT / witness_matched / EVA / FIXED_EDGE | mixed_C_to_y_given_D | 0.006157 | 0.002587 | 0.001110 | 0.002450 | 0.004628 | 0.003570 | 3/1025 |
| IT / witness_matched / EVA / FIXED_EDGE | within_fixed_classes | 0.192958 | 0.031209 | 0.025915 | 0.031136 | 0.037122 | 0.161748 | 1/1025 |
| IT / witness_matched / EVA / FIXED_EDGE | residual | 0.210469 | 0.036238 | 0.030395 | 0.036093 | 0.042447 | 0.174231 | 1/1025 |
| IT / witness_matched / EVA / FIXED_EDGE | chain_sum | 0.210728 | 0.036407 | 0.030524 | 0.036214 | 0.042588 | 0.174321 | 1/1025 |
| IT / witness_matched / STA / FREE | total | 0.240147 | 0.059057 | 0.051640 | 0.058921 | 0.066848 | 0.181090 | 1/1025 |
| IT / witness_matched / STA / FREE | coarse | 0.002469 | 0.000531 | 0.000069 | 0.000435 | 0.001553 | 0.001938 | 1/1025 |
| IT / witness_matched / STA / FREE | mixed_x_to_D_given_C | 0.015542 | 0.005296 | 0.003425 | 0.005274 | 0.007482 | 0.010246 | 1/1025 |
| IT / witness_matched / STA / FREE | mixed_C_to_y_given_D | 0.021170 | 0.006504 | 0.003995 | 0.006402 | 0.009598 | 0.014665 | 1/1025 |
| IT / witness_matched / STA / FREE | within_fixed_classes | 0.200966 | 0.046725 | 0.040252 | 0.046486 | 0.053957 | 0.154241 | 1/1025 |
| IT / witness_matched / STA / FREE | residual | 0.237678 | 0.058526 | 0.051108 | 0.058414 | 0.066360 | 0.179152 | 1/1025 |
| IT / witness_matched / STA / FREE | chain_sum | 0.240147 | 0.059057 | 0.051640 | 0.058921 | 0.066848 | 0.181090 | 1/1025 |
| IT / witness_matched / STA / FIXED_EDGE | total | 0.240147 | 0.061818 | 0.054817 | 0.061805 | 0.069644 | 0.178329 | 1/1025 |
| IT / witness_matched / STA / FIXED_EDGE | coarse | 0.002469 | 0.000788 | 0.000105 | 0.000688 | 0.002025 | 0.001681 | 9/1025 |
| IT / witness_matched / STA / FIXED_EDGE | mixed_x_to_D_given_C | 0.015542 | 0.005511 | 0.003496 | 0.005475 | 0.007962 | 0.010031 | 1/1025 |
| IT / witness_matched / STA / FIXED_EDGE | mixed_C_to_y_given_D | 0.021170 | 0.006274 | 0.004063 | 0.006197 | 0.009069 | 0.014896 | 1/1025 |
| IT / witness_matched / STA / FIXED_EDGE | within_fixed_classes | 0.200966 | 0.049245 | 0.042619 | 0.049165 | 0.056231 | 0.151721 | 1/1025 |
| IT / witness_matched / STA / FIXED_EDGE | residual | 0.237678 | 0.061030 | 0.054303 | 0.061009 | 0.068764 | 0.176648 | 1/1025 |
| IT / witness_matched / STA / FIXED_EDGE | chain_sum | 0.240147 | 0.061818 | 0.054817 | 0.061805 | 0.069644 | 0.178329 | 1/1025 |
