_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2065 — Held assignment of documented expansions from written context

## Source and eligibility

Read the exact paired E013 alignment and the original conservative
run ledger pinned in the registration. These are derived records
(Menota v0.9.9, CC BY-SA 4.0). Reuse the established paired-run
validator. Rebuild both layers, keep exact original page and line
event IDs and all exclusions, and reject incompatible runs.
A run never crosses an excluded record or changes original page
or line. No original XML, manuscript data, image or protected
source enters the study.

Take all accepted marked changed words with both neighbors in
the same original conservative run. The neighboring strings are
in the written layer. Use the exact marked middle string f,
its annotated expanded label d, and both original neighboring
widths. Layout s also has a second-position versus later bit
and a following-word-final bit, both within the conservative
run. These bits are editorial run positions. The two sign
features are the last codepoint of the preceding written word
and the first codepoint of the following written word.

Reuse the original E013 page-fold function. Form all unordered
pairs within the same held fold, exact f and two run-role bits.
Occurrences must be on distinct original page events and have
different exact documented expansions. Each expansion must have
a context-qualified occurrence for the same f on at least one
page outside the held fold. The pair is selected by the supplied
unordered labels and geometry. Exchange of which of its two
observed labels belongs to each position leaves that criterion
invariant. We score two exact assignment alternatives rather
than the inference of unknown candidate labels.

## Compared laws

All label prediction fits use only other folds. For each f,
the LAYOUT weight of candidate d includes the count at exact
(f,s) plus 16 times the fitted marginal share of d for f.
For each sign and its adjacent written width, smooth its
reported distribution at (f,width) toward a global add-one
distribution at strength 16. Give an unseen codepoint the
single unknown category. Smooth the sign distribution at
(f,width,d) toward that width-matched distribution with
the same strength.

LEFT and RIGHT multiply the LAYOUT weight by the corresponding
one-sign likelihood. BOTH uses their product. All four compare
the observed product of the two position weights with the
exchanged product and normalize the pair. Condition on the
two given labels and listed roles and widths. The two context
likelihoods are a fitted conditional-independence approximation.
No word identity outside the marked middle enters prediction.

## Decision and verification

BOTH minus LAYOUT is primary. Report four secondary contrasts
LEFT minus LAYOUT, RIGHT minus LAYOUT, BOTH minus LEFT and BOTH
minus RIGHT. Use equal written-type weighting after averaging
within type. For every contrast require at least 50 decisions,
six exact written types, and 15 original page events. Require
25 different forecasts spanning four types and ten page events.
Group ranges and every type deletion use fixed-fit scores. Also
require every single page deletion at the same sign and practical
.01-bit margin with a 10^-12 arithmetic guard. Equivalence
requires all safeguards within the margin. If deleting one page
leaves no scored queries, the comparison has insufficient support.
This is one recorded edition and a conditional candidate assignment,
with no estimate for new words or whole readings.

Producer enumerates different-label pairs directly. The auditor
joins distinct label lists, verifies every matched pair and
scores alternative odds as a ratio. Bind exact source census,
all original runs, both held/fitting page lists, every hashed
query, and each normalized probability on the nearest 10^30
grid. Owned controls exercise known context-dependent choices,
reversal, absent sign fallback and output verification. Preserve
failed or partial artifacts. One new pass per file in each of
two phases, time cap 240 seconds and memory 768 MiB per phase,
one MiB progress and eight MiB encoded result cap. Stop at guard
and retire any unused phase. No gate rescue or separate candidate
selection after the manuscript or historical record inputs open.
