# E696 — Qualification of a bounded unanchored letter-key search

## Plain-language explanation

**Question.** Can we explore hidden letter keys without supplying most of the
key, while checking that the search calculations are correct?

**Approach.** We built a bounded search that proposes letter swaps or replacements
and favors text that fits the frozen context model. A temperature schedule lets
it sometimes accept worse intermediate candidates and escape local traps.
Repeated cipher triples are counted once so each change needs less work. Before
using any real passage, we checked every key and possible change in 512 tiny
synthetic cases. An independent implementation replayed every search decision.

**Findings.** The calculations and replays agree. The search found the exact
best score in 510 cases and missed it in two. Both misses are preserved.
Numerical errors were below 1e-13 in these checks. The code is qualified for a
prospective bounded control, not certified to solve arbitrary ciphers.

**Limits.** These are small artificial cases. A heuristic can miss a better key,
and a language model can prefer a wrong key even when its optimization is
correct. Exact candidate scores do not prove an exhaustive optimum. No real
passage, native manuscript text or language identification was tested here.

**Next step.** Register new fixed known-source passages, remove all supplied
letter mappings, and distinguish true recovery, model misselection and search
failure. Preserve unsuccessful results instead of increasing the budget.

## Scope and method

[Original protocol](../experiments/E696_UNANCHORED_SEARCH_QUALIFICATION_PROTOCOL.md)
and [prospective floating policy](../experiments/E696_FLOAT_POLICY_AMENDMENT.md).
Both were frozen before implementation/results. No E695 condition is retried.

Observed opaque units map injectively to an explicit character alphabet. Unused
letters remain possible replacements; no unobserved cipher symbols are padded
into the key. No dictionary, teacher, source words or supplied mapping enters
inference. One move selects an observed position and candidate letter; it swaps
occupied values or replaces the value with an unused one. Small-case move graphs
are connected, so the representation does not omit legal observed mappings.

The fixed order2 alpha1/10 model scores cipher-trigram multiplicities including
BOS/BOS and EOS. Delta calculations update only affected factors. Restart0 uses
cipher versus training-letter frequencies; later restarts use seeded random
injective maps. The fixed temperature schedule is5.0→0.05. One acceptance coin
is consumed per proposal, including no-ops. Differences<=1e-10 are treated as
floating zeros. Scores are recentered every100 steps and raw drift recorded.
Initial and improving candidates are checked and ranked with exact rationals.
All exact ties among retained candidates are saved; this is not a full tie set.

## Qualification and independent audit

Twenty-six fixtures pass. The512 seed696 cases use alphabets2..4, observed1..3
units, synthetic training strings, three restarts and120 steps per restart.

| Check | Count |
|---|---:|
| Exhaustive injective keys | 3,313 |
| Every possible position/letter move | 27,269 |
| Independently replayed proposals | 184,320 |
| Exact exhaustive optimum found | 510 cases |
| Exact optimum missed | 2 cases |

Every factor score and delta agrees with direct text-level evaluation to the
registered1e-9 tolerance. Maximum observed discrepancy is7.11e-15; maximum
recenter drift1.78e-14. Each move preserves injectivity and observed scope.
Transported key scores agree under code-label renaming; frequency tie ordering
is declared and does not imply a label-invariant heuristic trajectory.

The separate saved-artifact audit independently rebuilds training count tables,
all Cartesian injection keys, move endpoints/connectivity, exact scores, search
RNG draws, acceptance decisions, retained candidates and best candidate classes.
It agrees with all saved results and the510/2 summary. It imports no producer
search, move or factor implementation.

Qualification summary,
audit,
preserved misses.
All cases, seeds, models, exact-map scores, move edges and complete search traces
are saved in the frozen compressed qualification ledger.

## Interpretation and limits

The510/512 outcome describes these small synthetic optimizations. It is not a
decipherment success rate, truth probability or scaling guarantee. Numerical
correctness, reaching a model optimum and recovering an actual plaintext are
three separate questions. The two misses prevent any completeness claim.

Both guarded runs were physically clean. No real source-window parsing, new
data, native/protected exposure, GPU, Azure, image, contact, publication or
usage reset. Qualified code is frozen; actual transfer needs its own protocol.
