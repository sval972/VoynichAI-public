# E246 — Supplying length resolves the documented English hidden-key failure

2026-10-04. All eight registered diagnostic gates pass with a complete independent audit. The selected English boundary-loss practice request improves **412→0edits** and chooses the correct source profile when each passage's true120-letter length is supplied. Latin remains exact. This is a strong bounded diagnosis of a practice-decoder failure, not an inferred Voynich length, complete historical key or broad generalization.

## What changed and what was fixed

We selected the first natural3%loss Latin and English E236requests in original order, plus their source-matched zero-loss controls:fourrequests/32model-restarttrials. The same original relabeled books, cipher streams, normalized context tables, rate-specific frequency starts, three random starts, two scoring profiles and100conditional-swapcap remain fixed. Only the interface's explicit per-message lengths and qualified supplied-length evaluator are added.

The solver receives opaque ID, book, streams, rate and four120lengths. Key, source label and true texts remain in the audit ledger. This is algorithmic withholding, not OS/template secrecy: matching the supplied relabeled book to its public original template could reveal a key, but this search does not do that.

## Recovery and key limits

Each request has four familiar120-character messages/480target characters. Zero/loss controls share passages and keys; they are not16independent source passages.

| Source | Loss | Old → supplied-length edits /480 | Exact messages | Selected profile | Observed-truth key agreement | Possible-parse key agreement | Unreachable labels |
|---|---:|---:|---:|---|---:|---:|---:|
| LA | 0.03 | 0 → 0 | 4 /4 | LA | 100.00% | 100.00% | 2 |
| EN | 0.03 | 412 → 0 | 4 /4 | EN | 100.00% | 95.24% | 2 |
| EN | 0 | 0 → 0 | 4 /4 | EN | 100.00% | 100.00% | 3 |
| LA | 0 | 0 → 0 | 4 /4 | LA | 100.00% | 100.00% | 2 |

Both natural-loss pooled requests are exact and select their true member of the supplied two-profile set. Latin had already become exact under E236; English previously selected Latin with412edits. The matching English E236arm had405edits. These baselines differ from E240's older unnormalized327-edit trap and are not interchangeable.

Both observed-truth keys are correct. Latin has all21possible-parse assignments correct. English has **20/20truth-observed assignments correct but only20/21possible-parse assignments correct** at loss. One assignment used only by alternative readings remains wrong. Exact reading of these passages therefore does not identify every relevant future assignment or the complete23-label key.

At supplied length, each loss case has two labels unreachable on every complete parse; swapping their target assignments gives two indistinguishable completions of a fixed observable key. English zero-loss has three unreachable labels/six completions. These statements are conditional on this supplied family, streams and lengths, not historical irrelevance. Matching selected/true-key objective comparison categories in source-array order are tie, tie, tie, tie.

All16zero-loss model trials, numeric/lexical record choices and selected profiles exactly reproduce E236 after removing only length/scope annotations. All32trials meet their conditional stop. No claim of full-neighborhood or global optimality is added.

## Independent evidence

All **145fixtures** in overlapping suites, **32qualified full trial replays**, **588literal trajectory points**, **8,096conditional endpoint swaps**, and **32independent literal-forward numeric endpoint message records** check exactly. The audit reconstructs the sourcebook/key relabeling, request pairing, original starts and length-conditioned support independently.

The specified first12fully reparsed swaps at each matching loss endpoint give24candidate keys/96message parses and zero improving candidates in those subsets. The other241swaps perendpoint are unexamined here; this is not a full-local certificate. Large lexical fields use shared qualified replay, with independent full large lexical extrema still limited.

Guarded primary 3.63min and audit 8.18min, all prior sealed hashes exact/no physical storage events. No new source/native/CAL/FINAL/public-confirmation text, emission model, GPU, Azure, reset, publication or researcher contact.

## Implications and next step

Supplying length changes the allowable reading/search landscape enough to remove this documented English failure without new starts or scoring weights. It does not show that a wider search alone solves the unrestricted problem, or that native length can be estimated reliably. The earlier E236failure, E240legacy-score limits and shuffled regressions remain preserved.

E244now tests different frozen sourcegroups with known keys, separating any score floor from key finding. A broader supplied-length hidden-key test requires its own registration after that audit; no favorable endpoint can silently replace its batch. Probability accounting, unknown-source refusal, historical-unit/encoding evidence and independent semantic anchors remain unresolved. Strict nativeE205book failures remain unchanged.

## Plain-language explanation

**Question.** Was the hidden-key failure partly caused by allowing the wrong number of decoded letters?

**Approach.** We kept the same passages, models and starting guesses, but told the decoder the true length of each passage. A separate program checked the searches and results.

**Findings.** The badly wrong English case became exact, and the Latin case stayed exact. The key was right for all letters actually used in those passages.

**Limitations.** We do not know Voynich's true decoded lengths. One English key assignment that could matter in other readings remains wrong, and these are familiar practice passages from a supplied modern system.

**Next step.** Check different passages, then test broader hidden-key recovery and whether the decoder can recognize unsupported input.

[Protocol](../experiments/E246_supplied_length_key_protocol_v1.md), all recovery rows, [audit](../results/E246/v1/validation.json).
