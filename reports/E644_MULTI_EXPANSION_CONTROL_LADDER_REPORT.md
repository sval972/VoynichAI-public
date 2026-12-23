_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E644: supplied lengths recover all multi-expansion controls

## Plain-language explanation

**Question.** Can our search recover an encoding when several ordinary letters
each produce two symbols? Earlier successful controls mostly used simpler keys.

**Approach.** Make 32 examples whose answers we know, using the same four fixed
vocabularies and 42 selected words. Vary how many letters expand: one, two, four,
or eight. Run a blind search first, freeze its answers, then give a fresh search
only the length of each letter's encoding. No actual symbol assignments or word
matches are supplied to either search.

**Findings.** Blind search solves 10 examples and leaves 22 unfinished. With the
length hints, all 32 are solved. Every returned answer agrees with the planted
encoding on all 42 intended words and every letter used in those words. This is
a useful computational advance: uncertainty about lengths is a major obstacle
on these examples. The hints also change how we construct the search problem,
so the comparison does not isolate a single algorithmic cause.

**Limits.** We do not have these hints for Voynich. The words were selected by
earlier experiments, and the 32 examples are related constructions rather than
an independent sample of historical writing. Matching an artificial answer
does not establish a real manuscript language, meaning, alphabet, or unique key.
Unused letters receive arbitrary valid assignments, which are not discoveries.

**Next.** Test whether constraints can rule out many wrong length combinations
at once, without seeing the true lengths. Require independently checked proofs
and recovery of known examples before considering manuscript use. Keep image
and historical evidence separate from formal symbol assignments.

## Registered design and complete coverage

Four existing all-unary templates retain their original 59-atom alphabets,
complete fixed vocabularies, letter inventories and selected words. Nested
expansion sets have sizes 1/2/4/8. Two encoder styles give 16 prefix-free teachers
and 16 globally non-uniquely-decodable teachers. The latter still have ordinary
literal solutions; they do not exclude other UD solutions or contextual reading.
All 1,344 planted equations and complete teacher keys pass independent checks.

receives teacher assignments, selected-word bindings, style labels or old search
separation, not human double blinding. No new native observations, protected
data or native search are introduced. Preparation parses retained E631 material
and selects its known controls; old native metadata is not claimed unread.

| Expanded letters | Blind prefix style | Blind concatenation style | Assisted each style |
| --- | --- | --- | --- |
| 1 | 1 possible / 3 unknown | 1 possible / 3 unknown | 4 possible |
| 2 | 1 possible / 3 unknown | 1 possible / 3 unknown | 4 possible |
| 4 | 1 possible / 3 unknown | 1 possible / 3 unknown | 4 possible |
| 8 | 2 possible / 2 unknown | 2 possible / 2 unknown | 4 possible |

All 32 cases are attempted in both conditions. All 64 compilations finish, so
the blind unknowns are subsequent search limits, not missing support tables.
All positive keys, rows, supports, full-key padding and completion counts pass
literal checks. No false negative or invalid positive occurs. The registered
prediction of more assisted positives on the jointly attempted cohort passes.
No monotonic difficulty curve, language ranking or population success rate is
inferred from these correlated examples.

First-witness diagnostics are computed only after output freezes: blind positives
match 420/420 intended equations and 202/202 observed unit assignments; assisted
positives match 1,344/1,344 equations and 680/680 observed assignments. Repeated
units/cases are not independent observations. Unobserved unit assignments and
uniqueness are not established. No teacher-selected alternative witness rescue.

Descriptive producer times: blind 818.46 seconds, assisted 27.35 seconds. Both
use the registered 15-second/100,000-node/state per-case search caps; their
compilers and available information differ, so these are not pure speed ratios.
All 66 correctness fixtures pass. Independent input, blind, assisted and final
comparison audits pass. The larger-table audits check planted alignment coverage
and literal returned certificates, not a new exhaustive enumeration of all keys.

## Preserved execution deviation

The oracle-pack creation was accidentally invoked directly rather than through
the storage wrapper. It completed before the original freezer stopped on a
missing guard receipt. No assisted search had run. The existing pack was neither
replaced nor regenerated. A prospective v2 amendment separately verified its
unchanged bytes, identical bare models and all 32 length vectors under monitoring;
the v2 freezer then admitted that pack. This verification is not represented as
monitoring the original creation. Original scripts and failure records remain.
All actual monitored stages terminate with zero return codes and no physical

Sources: [protocol](../experiments/E644_MULTI_EXPANSION_CONTROL_LADDER_PROTOCOL.md),
paired summary,
independent comparison,
receipt amendment.
