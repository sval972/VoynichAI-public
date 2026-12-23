# E620: which observations break the remaining word guess?

## Plain-language explanation

**Question.** E619 rejected the last fixed word proposal, but why did it fail?
Was there a small, understandable conflict rather than just a large solver result?

**Approach.** For every remaining candidate branch, we removed observations
one at a time while keeping a proved conflict. Two fixed removal orders guard
against presenting one particular reduced set as uniquely responsible. Whenever
removing an observation makes the set fit, we save an actual compatible key.

**Finding.** All ten branches still fit the original twelve observations.
Each fails on a small set of three or four later word requirements. The most
common conflicting set is `qokeedy`, `qokain`, and `qokedy`: within that set,
removing any word makes a fit possible, but the three cannot share one key.
The independent integer solver confirms every reported conflict.

**A useful explanation.** Adding `qokedy` alone to the old twelve-observation
test is sufficient to reject all ten branches across the eight surviving cases.
This follows logically from the confirmed conflicts; no new search is needed.
The word was frequency-selected before these tests, but its explanatory role
was identified afterward. We do not claim it is the only possible useful addition.

**Limits.** These are EVA transcription word types, not translated words.
The conflicts reject the particular six-word guess plus fixed dictionary/code
assumptions, not Hebrew or another language. A small conflicting set is not
necessarily the smallest among every possible set. Similar spelling does not
establish a grammatical rule, sound value or meaning.

**Next.** Preserve this completed falsification and review precisely which
transcription routes, directions and representation assumptions were covered.
Then move to broader model evaluation and stronger independently grounded
reading constraints; do not generate another attractive word list from a tiny fit.

## Registered method and complete evidence

All ten native-negative E619 mandatory query-key branches are retained across
eight P01 targets. Original dictionaries, full alphabets, inventories, code bounds,
base query bindings and eighteen COMPLETE E617 factors are unchanged. First
test groups0–11, then greedily remove groups in ascending and descending order.
Only completed IMPOSSIBLE permits deletion; UNKNOWN cannot establish it or
irreducibility. Exact repeated branch/subset decisions share computation and
retain references. No new plaintext guesses or UD requirement is introduced.

There are362 distinct subset calls:74 possible,288 impossible,zero censors.
All ten twelve-group branches are possible, so every one of the eight original
families remains possible before the added evidence. All20 order results are
deletion-irreducible: each retained group's removal has a checked literal key
for the smaller subset. Sixteen order results have3 groups andfour have4 groups.
The two orders are correlated explanations, not twenty independent experiments.

| Conflicting EVA word types | Order results | Distinct branches |
|---|---:|---:|
| qokeedy, qokain, qokedy | 16 | 8 |
| qokeedy, qokain, qokedy, qokaiin | 2 | 2 |
| qokeedy, qokeey, qokain, qokedy | 2 | 2 |

The branch counts overlap across rows. Every core contains a newly added
observation. No two-group core was found by these two orders, and no global
minimum-size claim is made. For a three-group core, each of its own two-group
subsets is possible; this does not establish that all pairs elsewhere are possible.

## Independent proof checks and single-addition corollary

The auditor imports neither deletion helper, table solver nor producer. It
replays selection and deletion states, verifies every positive literal factor/
dictionary-subset witness and original P(D-s,M-s) count, confirms final cores
using independently encoded QF_LIA formulas, and checks every completed negative
deletion set contains its confirmed final core. Twelve distinct integer checks
confirm all20 order cores; repeated identical subsets share confirmation only.
All74 positive subset certificates are checked. The source renderer/direction
is verified for every observation label, with no physical image claim.

The report-only `qokedy` corollary has its own source-bound receipt and explicit
ten-branch proof chain. For each branch, at least one confirmed core is a subset
of groups0–11 plusgroup13 (`qokedy`). Impossibility of that core implies
impossibility of this thirteen-observation superset. Complete query-branch
coverage then excludes all eight families for that augmented test. This is a
retrospective logical explanation of registered results, not a new held-out
prediction, unique cause claim, or frequency/significance test.

Six scientific fixtures include all18 nonconstant monotone conflict functions
on three groups under all six orders:108 exhaustive checks, plus censor safety.
All five audit gates pass. Producer body 6.021224 seconds; audit body
5.121577 seconds. All terminal storage guards are clean. No new native
corpus/image or protected exposure, Azure, publication or researcher contact.

Observation: common-key conflicts are localized to the listed small conditional
sets. Inference: agreement across multiple observations matters more than an
isolated attractive fit. No language, actual reading, physical glyph identity,
translation, global code-family exclusion or decipherment is established.

Sources: [protocol](../experiments/E620_CONFLICT_LOCALIZATION_PROTOCOL.md),
audit,
core list,
single-addition proof.
