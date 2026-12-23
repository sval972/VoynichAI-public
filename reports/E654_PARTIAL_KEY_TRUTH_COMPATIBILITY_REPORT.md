# E654: a blank assignment is different from a wrong assignment

## Plain-language explanation

**Question.** When a saved answer leaves a letter unassigned, could the correct
value still complete it? We must not call an arbitrary filler value a recovered
letter or treat an incomplete answer as necessarily wrong.

**Approach.** Check the original partial maps directly against the known answers
for all67successful control queries. Reject a conflict explicitly, or construct
one compatible completion using the known answer. This is a diagnostic with
oracle information, not another decoder run or a correction to its old score.

**Findings.** Among the20four-identity fits,18fully recover the mapping for units
used in the example words, one remains compatible but incomplete, and one
contains a conflicting assignment. The incomplete case can be completed
correctly. Across all repeated arms,62maps fully match the observed mapping,
three are compatible but incomplete, and two conflict. The latter five query
results reuse two underlying examples; they are not independent discoveries.

**Significance.** The word-clue result is useful, but20fits is not20recovered
keys. We now separate recovery, incomplete compatibility and contradiction.
E652's two-key ambiguity certificates remain valid: a partial map can permit
both a correct completion and a different one.

**Limitations.** Supplying the correct missing values is not recovery by the
model. Agreement on observed units does not recover an unused alphabet or make
word meanings unique. These are constructed controls, not manuscript letters,
names, languages or translations.

**Next step.** Close this interpretation issue. Use independently fixed corpus
constraints and fresh unused-word/context predictions, preserving missing-word
and uncertain-reading controls. Do not keep tuning padding or repeat old fits
until they appear correct. Native decoder/optical gates remain unchanged.

## Audited original partial-map classes

|Original condition|Fully observed mapping recovered|Compatible but incomplete|Contradicted observed mapping|
|---|---:|---:|---:|
|No identity|8|0|0|
|One identity|18|1|0|
|Two identities|18|1|1|
|Four identities|18|1|1|

This table covers the saved positives, not the32case denominator per E650 arm.
Unfinished queries remain unfinished in E650. In particular one correct identity
gives18fully observed recoveries plus one compatible incomplete map; two or four
give18recoveries, one incomplete and one contradicted map. No old first witness,
raw observation, source word, budget, prediction or score is changed.

There are134agreement questions. A partial key is compatible with the exact
entire teacher key in56cases, and with the teacher restriction on actually used
units in65cases. The nine-case difference concerns assignments outside those
generating words and must not be counted as nine observed-reading failures.
Eleven complete-teacher conflicts plus two observed-restriction conflicts give
13relative conflict certificates;121oracle completions verify. None excludes
the ordinary word-fit parent, a language or a native model family.

## Literal rule and certificate

Merge the requested teacher assignments with the old partial key. A different
value for the same unit is UNIT_DISAGREEMENT. A requested code owned by another
assigned unit is CODEWORD_OWNERSHIP_CONFLICT. Both have explicit two-assignment
witnesses. Otherwise the injective union extends in the original finite domain;
remaining units receive the first unused codes in length/original-alphabet order.
If the original domain has Dcodes, Munits and bmerged bindings, its exact number
of unrestricted completions is P(D-b,M-b), not a confidence or word probability.

For each positive completion, all42intended word equations and original word
hints are checked literally. The observed restriction includes every unit in
those intended words, so adding its true values does not estimate their sounds
or meanings: they are supplied by the oracle. Original supplied-key witnesses
remain separate, including the arbitrary E652 padding and its explicit labels.

## Checks and scope

Ten scientific fixtures and all5,160finite partial/teacher/request combinations
agree with independent enumeration of154,800full keys,
including exact completion counts and conflict witnesses. The67saved maps and
134questions freeze before a separate literal audit of unions, deterministic
padding, original hints, all word equations and classifications. No key search,
new compiler, model fitting or native data is used.

Producer0.53s; independent trace audit0.09s. All four
guards finish cleanly without physical storage errors. No source replacement,
normalization, protected/image exposure, GPU/Azure, publication/contact or reset.

[Protocol](../experiments/E654_PARTIAL_KEY_TRUTH_COMPATIBILITY_PROTOCOL.md),
audit.
