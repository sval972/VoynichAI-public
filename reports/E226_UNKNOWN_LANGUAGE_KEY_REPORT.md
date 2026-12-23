# E226 — Recovering a key without the source-language label

2026-10-04. Registered gates **{'all_natural_models_correct': True, 'natural_ninety_percent_each': True, 'one_exact_natural_each': True, 'all_restarts_converged': True, 'interface_start_score_selection_exact': True}**; joint unknown-label gate **True**. All scientific/interface/numerical verification passes independently of recovery success.

## Question and prospective intervention

E223 recovered all eight pooled natural requests when supplied the source-language model. This experiment removes that label from exactly its16POOLED requests and scrambles presentation by opaque request ID. The solver sees only request ID and four120-symbol streams; neither language/kind/truth nor old source-selected frequency start is an input. Both candidate profiles get the same three already registered E223 random starts, plus their OWN frequency-rank start based solely on the first stream. The separately frozen two language models are unchanged. Four starts per model,100strict improving swaps, exact scores and lexical endpoint selection remain fixed. No outcome-selected extra restart or profile tuning.

Scores are comparable under this explicit fixed-length normalized-model objective: each candidate scores the same480characters/stream boundaries, with the same alphabet-size factors. This is closed selection between EN/LA models, not a prior-weighted posterior over all languages. An exact score tie preserves both winning model labels and marks identification ambiguous; deterministic display choice is recorded separately.

## Results

| Audit source | Kind | Correct normalized characters | Agreement | Exact complete requests | Correct natural model requests | Model ties | Selected profiles |
|---|---|---:|---:|---:|---:|---:|---|
| LA | natural | 1920/1920 | 100.000000% | 4/4 | 4 | 0 | {'LA': 4} |
| LA | shuffled | 277/1920 | 14.427083% | 0/4 | None | 0 | {'LA': 4} |
| EN | natural | 1920/1920 | 100.000000% | 4/4 | 4 | 0 | {'EN': 4} |
| EN | shuffled | 167/1920 | 8.697917% | 0/4 | None | 0 | {'LA': 4} |

Natural results: **LA 100.000000% agreement/4 exactrequests/4 correctprofile; EN 100.000000% agreement/4 exactrequests/4 correctprofile**. Shuffled source labels describe where letters originated; a selected profile is not proof that shuffled text has that language or meaning. No refusal model or calibrated confidence threshold was added. The four permutations reuse the same four messages per language, so32source-message evaluations across eight natural requests do not represent32independent new texts.

## Verification

All26fixtures pass. Independent reconstruction checks request stripping/order, audit mapping, random seeds and each profile's first-stream frequency start. All128trials reproduce qualified exact best-step replay; all64true-profile trials are bit-exact E223 baselines. Independent literal scoring checks **2075** accepted trajectory points/ratios and **32,384** endpoint neighbors; total proposal evaluations **524975**. Exact model/key selection, ties, observed assignment ambiguity, metrics and five gates agree. Full proposal replay shares the separately qualified kernel, not a second independent large-key search algorithm. Interface separation is an algorithmic contract, not cryptographic/OS/human secrecy.

Guarded prepare/search/audit durations **2.62/364.05/450.25s**; no physical storage events. Source/hash preservation checks pass; all E218/E222 failures and E223 successes remain. E225budget expansion remains deferred/unregistered/unexecuted.

## Limits and next step

The family, alphabet and component structure remain supplied. Normalized spaces and historical sound values are not recovered. These adaptive already exposed FIT sources are not fresh heldout validation; the search can converge locally to a wrong answer, and a two-profile win need not generalize to arbitrary languages or ciphers. No native/CAL/FINAL text, new fitting, GPU, Azure, reset, publication or researcher contact. Next separately qualify richer context with uncertain character grouping, then register full-cipher known-answer tests before any native use. Broader source groups and explicit nonsemantic rejection remain independent unmet gates.

## Plain-language explanation

**Question.** Can our search recover a hidden key when we stop telling it which of two languages the practice text came from?

**Approach.** We let both fixed language models try the same messages with equal search budgets, then compare exact scores. We verify answers against originals kept out of the solver inputs.

**Findings.** LA 100.000000% agreement/4 exactrequests/4 correctprofile; EN 100.000000% agreement/4 exactrequests/4 correctprofile. The table also shows how the search behaves on shuffled letters.

**Limitations.** We still tell the search the encoding structure, use only two possible language models and reuse a few practice passages. Picking a model for nonsense is possible, so this is neither a general language detector nor a Voynich translation.

**Next step.** Remove the supplied character grouping in a separate controlled experiment while preserving ambiguity and checking known answers.

[Protocol](../experiments/E226_unknown_language_protocol_v1.md), all requests/answers, [audit](../results/E226/v1/validation.json).
