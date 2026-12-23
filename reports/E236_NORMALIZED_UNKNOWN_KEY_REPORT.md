# E236 — Normalization fixes Latin practice recovery but leaves English key search failing

2026-10-04. Independent mathematical audit passes; the registered paired hidden-key gate **FAILS**. Latin natural boundary-loss requests become exact, but English aggregate errors regress. Successful supplied-key parsing does not guarantee successful key search.

## Fixed question and intervention

We divide every frozen character-context factor by23 and change nothing else from E233: all32requests, original cipher streams, modern family/book shape, two candidate profiles, three random starts and rate-specific frequency starts, four key replicas, and100conditional-swap cap remain fixed. The solver still receives only opaque ID, relabeled book, four streams and channel rate; it does not receive true length, plaintext, key or language label. This is algorithmic interface withholding, not OS/template secrecy.

All128zero-loss trials and complete selections reproduce E233 exactly after scaling scores by23^-480 and per-message masses by23^-120. Every same-rate model start list remains unchanged. At boundary loss, different-length candidate readings receive different scaling, changing both parsing and the key-search landscape.

## Recovery, including regressions

Each row represents four dependent key replicas of the same480-character passage group, not1,920independent source characters. Edit distance is summed separately across messages. Earlier aligned-letter agreement measures are not substituted for this CER.

| Source | Kind | Loss | Old → new edits /1,920 | New CER | Exact requests /4 | Correct natural profile /4 | Improved / regressed requests |
|---|---|---:|---:|---:|---:|---:|---:|
| LA | natural | 0 | 0 → 0 | 0.000000% | 4 | 4 | 0 / 0 |
| LA | natural | 0.03 | 16 → 0 | 0.000000% | 4 | 4 | 4 / 0 |
| LA | shuffled | 0 | 1546 → 1546 | 80.520833% | 0 | undefined | 0 / 0 |
| LA | shuffled | 0.03 | 1623 → 1493 | 77.760417% | 0 | undefined | 4 / 0 |
| EN | natural | 0 | 0 → 0 | 0.000000% | 4 | 4 | 0 / 0 |
| EN | natural | 0.03 | 1169 → 1241 | 64.635417% | 0 | 1 | 2 / 2 |
| EN | shuffled | 0 | 1611 → 1611 | 83.906250% | 0 | undefined | 0 / 0 |
| EN | shuffled | 0.03 | 1687 → 1545 | 80.468750% | 0 | undefined | 3 / 1 |

Latin natural loss improves **16→0edits**, allfourpooledrequests/16individual-message evaluations exact. All21basis assignments possible on complete parses are recovered; two unreachable symbols retain two indistinguishable key completions.

English natural loss worsens **1,169→1,241edits (60.885417%→64.635417%)**. Two requests improve and two regress; no pooled request is exact, and onlyoneof four selects English, previouslytwo. Pooled natural errors worsen1,185→1,241, a regression of56edits; this fails the strict-improvement gate as well as the English no-worse gate.

| Source | Key replica | Selected profile | Old → new edits /480 | Observed-truth key agreement | Possible-parse key agreement |
|---|---:|---|---:|---:|---:|
| LA | 0 | LA | 4 → 0 | 100.00% | 100.00% |
| EN | 1 | LA | 327 → 412 | 15.00% | 17.39% |
| EN | 3 | LA | 419 → 402 | 10.00% | 17.39% |
| LA | 2 | LA | 4 → 0 | 100.00% | 100.00% |
| EN | 0 | LA | 419 → 425 | 0.00% | 0.00% |
| LA | 3 | LA | 4 → 0 | 100.00% | 100.00% |
| EN | 2 | EN | 4 → 2 | 100.00% | 91.30% |
| LA | 1 | LA | 4 → 0 | 100.00% | 100.00% |

The English replica with all20truth-observed labels correct retains **two reading edits** and21/23possible-parse assignments correct. The remaining labels can occur in alternative parses; they are not declared irrelevant. Its residual errors are consistent with E235's supplied-key wrong-length floor. E242 removes that floor only by additionally supplying true length. Three English matching endpoints still score strictly below their true key's full best-path score. Matching natural certificates remain five ties and three true-key-above-selected cases.

Every shuffled request still chooses Latin, with no rejection decision, despite roughly78–80%CER at loss. Improvements on these invertible random-text controls do not establish semantic discrimination.

## Registered gates and search limits

| Frozen gate | Result |
|---|---|
| zero_E233_all128trials_rescaled_selection_exact | PASS |
| natural_loss_ten_percent_each | FAIL |
| all_natural_loss_truth_observed_keys_exact | FAIL |
| all_natural_loss_models_correct | FAIL |
| all_registered_conditional_converged | PASS |
| source_interface_starts_score_metrics_exact | PASS |
| no_worse_natural_loss_each | FAIL |
| strict_pooled_natural_loss_improvement | FAIL |

All256trials reach their conditional stop. That checks the selected reading's key swaps, not every reparsed neighbor or a global optimum. For the two preselected first natural-loss matching endpoints, all253fully reparsed single swaps independently have zero improvements, with Latinone/Englishthreeequal-score neighbors. The English endpoint has405matching-model edits and a higher-scoring true key: it is still a full single-swap trap. Other restart full neighborhoods and global optimality remain unqualified.

## Verification and next decision

All **98fixtures**, **256qualified full search replays**, **4,069 literal trajectory points**, **64,768conditional endpoint neighbors**, and **506independent renamed-book full neighbors** check exactly; **1,029,457** conditional proposals. Sources, keys, starts, profile selection, metrics, gate predicates and prior sealed hashes remain exact. Large full lexical extrema are shared qualified replay, not a fresh independent large-lex proof.

Guarded primary 28.11min and audit 37.59min, no physical storage events. Original long primary's actual computing child was also observed by the qualified OP001companion; its launcher limitation remains documented. No new native/CAL/FINAL/source/public confirmation, GPU, Azure, reset, publication or researcher contact.

Normalization remains useful for removing the identified length reward and for supplied-key readings. It cannot be adopted as a successful hidden-key solution. E240's unchanged old-objective three-cycle diagnostic is independently auditing a larger neighborhood; it does not automatically qualify the normalized objective. E243 has prepared different sourcegroups without success-based selection. After those fixed checks, freeze broader known-key benchmarks and a separately qualified supplied-length key-search diagnostic. Length, modern family and alphabet remain oracle information; no historical language or mechanism is established.

## Plain-language explanation

**Question.** Does correcting a scoring bias let the decoder find the hidden key as well as read text with a supplied key?

**Approach.** We used the same encoded passages and starting guesses, changed one scoring factor, and independently checked the complete searches.

**Findings.** Latin passages became exact. English remained badly wrong overall and got slightly worse, although one correctly recovered key produced only two reading errors.

**Limitations.** A good reading rule can still get stuck while finding a key. We supplied a modern coding system and tested familiar passages, so this is no Voynich decipherment.

**Next step.** Check larger key changes, test different sourcegroups, and isolate the role of text length before considering manuscript application.

[Protocol](../experiments/E236_normalized_unknown_key_protocol_v1.md), paired recovery, model certificates, [audit](../results/E236/v1/validation.json).
