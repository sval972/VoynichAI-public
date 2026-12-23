# E249 — Supplied length helps, but broader hidden-key recovery still fails

2026-10-04. Independent audit passes; the joint registered recovery target **FAILS**. 14/16requests are exact. English replica1fails at zero loss and3%boundary loss despite supplied120-letter lengths. Selected readings have415and411edits respectively, both wrongly selecting the Latin profile. The original E246success therefore does not establish reliable recovery across this fixed broader batch and all old key replicas.

## Frozen question and sources

The exact E243batch supplies four different-group natural passages per language, each120letters. All original streams are reused; no re-encoding or favorable passage substitution. Four old E223natural POOLED key replicas perlanguage are applied to the relabelled supplied book, with paired zero/3%loss controls. These16requests reuse only eight passages from the same two previously exposed sourceworks; they are not64independent texts or a pristine heldout test.

Only true length was added to the fixed normalized E221trigram search. Each profile uses the unchanged frequency initialization and three common E226random starts,100conditional-swapcap and E246solver. The solver sees opaque request ID, book, streams, rate and lengths. Source labels, keys and texts are audit-only, though a supplied public template could reveal a key through matching; this solver does not perform that matching.

E244established exact matching-profile known-key readings on all eight broader passages, even without supplied length. There is no paired unrestricted hidden-key experiment on these exact broader requests; comparison with E236cannot be presented as a causal before/after recovery gain.

## All recovery outcomes

| Request | Source | Replica | Loss | Edits | Exact messages | Selected profile | Truth-observed key agreement | Possible-parse key agreement |
|---:|---|---:|---:|---:|---:|---|---:|---:|
| 0 | EN | 1 | 0.03 | 411 /480 | 0 /4 | LA | 5.00% | 4.76% |
| 1 | LA | 2 | 0 | 0 /480 | 4 /4 | LA | 100.00% | 100.00% |
| 2 | EN | 2 | 0 | 0 /480 | 4 /4 | EN | 100.00% | 100.00% |
| 3 | EN | 2 | 0.03 | 0 /480 | 4 /4 | EN | 100.00% | 95.24% |
| 4 | EN | 0 | 0 | 0 /480 | 4 /4 | EN | 100.00% | 100.00% |
| 5 | EN | 1 | 0 | 415 /480 | 0 /4 | LA | 5.00% | 5.00% |
| 6 | LA | 0 | 0.03 | 0 /480 | 4 /4 | LA | 100.00% | 100.00% |
| 7 | LA | 1 | 0.03 | 0 /480 | 4 /4 | LA | 100.00% | 100.00% |
| 8 | EN | 3 | 0.03 | 0 /480 | 4 /4 | EN | 100.00% | 100.00% |
| 9 | EN | 0 | 0.03 | 0 /480 | 4 /4 | EN | 100.00% | 95.24% |
| 10 | EN | 3 | 0 | 0 /480 | 4 /4 | EN | 100.00% | 100.00% |
| 11 | LA | 0 | 0 | 0 /480 | 4 /4 | LA | 100.00% | 100.00% |
| 12 | LA | 1 | 0 | 0 /480 | 4 /4 | LA | 100.00% | 100.00% |
| 13 | LA | 2 | 0.03 | 0 /480 | 4 /4 | LA | 100.00% | 100.00% |
| 14 | LA | 3 | 0.03 | 0 /480 | 4 /4 | LA | 100.00% | 100.00% |
| 15 | LA | 3 | 0 | 0 /480 | 4 /4 | LA | 100.00% | 100.00% |

All eight Latin requests and six of eight English requests are exact. Sevenofeightlossrequests and sevenofeightzerorequests are exact. Pooledloss error411/3840=10.703125%; zero-loss error415/3840=10.807292%. Replica/control conditions share text and are not independent semantic samples.

For the two failing requests, the matching English arms have367(loss)and358(zero)edits. Their true keys score strictly above the matching arms' selected endpoints. A better matching-profile solution therefore exists: these failures cannot be blamed on an unavoidable matching-profile score floor. This does not locate every cause of the search failure or prove the true key globally optimal.

Exact text is not a complete key. Two English loss replicas retain20/21possible-parse assignments correct despite exact observed readings; their truth-observed assignments are correct. The remaining unreachable assignments permit factorial equivalent completions conditional on a fixed observable key. Zero English cases have three unreachable labels/six completions; loss cases and Latin cases have two/two. No unique23-letter key is established.

## Registered gates and audit

| Registered gate | Outcome |
|---|---|
| all_eight_zero_requests_exact | FAIL |
| all_zero_truth_observed_keys_exact | FAIL |
| each_loss_one_percent | FAIL |
| all_loss_truth_observed_keys_exact | FAIL |
| all_loss_closed_set_profiles_correct | FAIL |
| all128_conditional_stops | PASS |
| all_eight_loss_requests_exact | FAIL |
| all_matching_true_key_parses_exact_and_supplied_lengths_respected | PASS |

All128trials stop conditionally, but that refers to changing the key while keeping the currently selected base reading fixed. It is not full reparsing of every alternative key. All96specified first12full swaps at eight matching loss endpoints yield no improvements; the other241swaps/endpoint remain unexamined. Even the failed English endpoint has no improvements in this small subset. No full-local/global certificate follows.

All145overlapping fixtures,128qualified trial replays,2210literal trajectory points,32384independent conditional swaps,96independent full subsetkeys and128literal-forward numeric endpoint message records match. Original source packets/groups/roles, book permutations, common starts and length-conditioned support are independently reconstructed. Large lexical fields use qualified shared replay; independent full large extrema remain limited.

Guarded primary13.22min/audit30.79min, prior seals exact/no physical storage events. No native/CAL/FINAL/new corpus, GPU, Azure, reset, contact or publication.

## Research decision and next step

Preserve E246's bounded success and E249's broader failure together. Supplied length is useful additional information, but does not make the fixed initialization/search robust across key replicas. Closed-set profile recovery success on practice passages is not historical language identification.

Register a bounded diagnosis of the first failing request: distinguish conditional stopping from fully reparsed neighborhood stopping, retaining the zero-loss companion. No new starts, favorable corpus selection or table repair should precede that diagnosis. Practical pruning E250is independently audited in parallel; native table mismatch E251and literal witness concordance E253remain separate and cannot be rescued by practice-key search alone.

## Plain-language explanation

**Question.** Does telling the decoder the true passage length make hidden-key recovery reliable on more practice passages and keys?

**Approach.** We froze the passages, all four old key versions and starting guesses, then checked every result independently.

**Findings.** Fourteen requests were read exactly. One English key version failed twice, including when no boundaries were lost. We know a better reading exists because its true key reads those passages exactly and scores higher under the English model.

**Limitations.** This is a supplied modern practice cipher. We do not know Voynich's decoded length or encoding, and perfect readings here do not identify every key assignment.

**Next step.** Find out whether the failed search stopped too early when changing the reading and key together, while continuing to examine actual manuscript writing rules.

[Protocol](../experiments/E249_broader_supplied_length_hidden_key_protocol_v1.md), all rows, [audit](../results/E249/v1/validation.json), limited full swaps.
