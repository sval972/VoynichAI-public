# E1282 — Does within-line word reuse favor repeated types?

4 November 2026. Cycle 42 block 2 decision and protocol.

Select a test of how a fixed reuse probability is allocated.
Frequency reinforcement favors words already seen repeatedly.
A simple eligibility mechanism favors all previously seen
types equally. A lexical availability account can favor
already-seen words that are likely under the local spelling
law, independently of their multiplicity. E1133 varied the
scope of a frequency cache. E1159 compared editing and exact
copying with a matched onset distribution. E1209 supplied the
entire line inventory. E1210–11 used a persistent latent word
and compared it with redraw, rather than holding total reuse
mass equal across different allocations. Park a cache-size
or mixing-rate sweep and a return to the closed spacing tests.

Use exact E1165 EVA TRAIN frames and phase-matched E1193/E1198
numeric fits. Four frame and eight numeric passes total.
Hash lookups miss bounded coverage. Reconcile E1182, E1193,
E1198 and E1211. Preserve the two witnesses, groups, folds
and E1182 exclusions. Verify each E1198 admitted line identity,
events and word count. No new fit, raw, image, protected or
external source access.

Supply the complete first word, then forecast each next
complete grouped word including its stop under the E1210
baseline. Use only the actual prefix of that line. Do not
use future targets or other lines in the cache. Eligible
prefixes contain at least two distinct words with unequal
prior counts. For each define the same mixture with baseline
weight 11/12 and copy weight 1/12, using E1210's fixed rate.
COUNT chooses a prior word in proportion to its occurrences
in the prefix. TYPE chooses uniformly among distinct prefix
words. LEX chooses in proportion to each prefix word's
baseline probability in the current boundary context.
The total model probability of predicting any seen word is
exactly the same for all three. All other predictions are
also identical. This isolates allocation and cannot improve
the model's total repeat probability.

Before scoring require 100 eligible prefixes in 12 physical
groups and 20 reused targets in eight groups in both views.
Keep every eligible prefix in the primary score, including
unseen targets that have exactly equal model probabilities.
If support fails report UNASSESSABLE_REUSE_SUPPORT without
probability scores. Otherwise score equal physical group
bits per eligible target, 2,000 paired draws and seeds
1282000/1282001. A law wins if it beats both others by more
than .01 bits with positive lower ranges in both views.
Otherwise UNRESOLVED. Report COUNT minus TYPE separately,
all other contrasts, and reused-target scores descriptively.
No change to the mixture rate, history length, grouping or
minimum support after outcomes.

Verify prefix indexing, normalization and common reuse
mass, three-way allocation on owned controls, off-fold and
event identity, readiness refusal and both receipt paths.
Auditor uses independent prefix counts and direct event
word probabilities. Run both real metadata preflights
before freeze. Expected under 60 seconds and 32 MiB per
phase, caps 300 seconds and 32 MiB. Preserve partials and
retire unused passes. Related adaptive TRAIN witnesses and
supplied prefixes limit interpretation. Allocation fit
does not identify a production mechanism or meaning.
