# E222 — Richer objective still fails same-budget unknown-key recovery

2026-10-04. Registered recovery gates: **{'matching_ninety_percent_each': False, 'matching_above_other_each': True, 'one_exact_each': False, 'matching_above_E218_each': False, 'all_restarts_converged': True}**. Joint recovery **FAIL**. All numerical/source-interface checks pass.

## Question and fixed intervention

E221's trigram objective ranks the audit true key above every old wrong endpoint on eight natural messages. E222 tests whether the same four-start, strictly improving letter-swap search can find those keys without reading audit truth. Only the score changes from E218; requests, four starts, two language arms, 100-step cap, tie rule and endpoint selection remain fixed. The known artificial family, token component structure and source language are supplied. No new sources, fitting, normalization, word spacing or key seeds are added.

## Results

| Source | Kind | Model arm | Correct characters | Aligned agreement | Exact messages | Score certificates |
|---|---|---|---:|---:|---:|---|
| LA | natural | MATCHING | 276/480 | 57.500000% | 0/4 | {'wrong_selected_above_truth': 1, 'truth_above_selected': 3} |
| LA | natural | OTHER_LANGUAGE | 115/480 | 23.958333% | 0/4 | {'wrong_selected_above_truth': 4} |
| LA | shuffled | MATCHING | 57/480 | 11.875000% | 0/4 | {'wrong_selected_above_truth': 4} |
| LA | shuffled | OTHER_LANGUAGE | 50/480 | 10.416667% | 0/4 | {'wrong_selected_above_truth': 4} |
| EN | natural | MATCHING | 212/480 | 44.166667% | 0/4 | {'truth_above_selected': 4} |
| EN | natural | OTHER_LANGUAGE | 40/480 | 8.333333% | 0/4 | {'wrong_selected_above_truth': 4} |
| EN | shuffled | MATCHING | 24/480 | 5.000000% | 0/4 | {'wrong_selected_above_truth': 4} |
| EN | shuffled | OTHER_LANGUAGE | 25/480 | 5.208333% | 0/4 | {'wrong_selected_above_truth': 4} |

Natural matching Latin rises from **143/480 (29.791667%)** to **276/480 (57.5%)**. English falls from **256/480 (53.333333%)** to **212/480 (44.166667%)**. Both still beat their wrong-language arms, but neither reaches 90%; there are **zero exact complete messages across all 32 arms**. All 128 restarts converge to points with no improving single swap. Mathematical convergence is not recovery.

For the eight natural matching messages, the true key outscores the selected key in **seven**, indicating a missed better solution. In **one Latin message**, a newly found wrong key outscores truth, indicating a residual objective failure. This does not contradict E221: its comparison covered a fixed collection of older keys, not every possible wrong key. Pooled all-arm categories are separately retained and include wrong-language and shuffled controls; they are not the natural-message failure breakdown.

## Verification and preservation

All26 scientific fixtures pass. The audit exactly replays all128 searches with the separately qualified E220 kernel, then independently scores **1,884** saved trajectory points and all **32,384** final neighbors by literal character positions. Initial seeds and all endpoint selection, aligned metrics, observed-symbol assignment accuracy, unused-key completions, truth-score certificates and gates agree. The full proposal replay checks **476,652** proposals but shares the qualified search implementation; it is not a second independently written large-key search. Main inputs exclude audit truth/source passages. This interface separation is not an operating-system secrecy claim; the project already held the exposed FIT sources.

Primary takes **103.15s**, audit **137.77s**. Both guards finish without physical storage events. Source normalization, prior exposures, all failed gates, trajectories and wrong answers remain. No native/CAL/FINAL, GPU, Azure, reset, publication or researcher contact.

## Limits and next step

These length-120, previously exposed FIT examples and random key assignments are known-answer capacity controls, not fresh linguistic evaluation or native readings. Aligned character agreement is not variable-length CER, percent of Voynich deciphered, restored word spaces or a historical language certificate. Unobserved letters have multiple indistinguishable key completions.

Register E223 to test the added-information effect of four known messages sharing one hidden key versus one message, using separate stream boundaries, fixed trigram weights, identical four starts and same search cap within each comparison. All source messages must already be permitted; no corpus expansion or hidden native key selection. In parallel, a separately registered generated fixed-rule control can assess the specificity of vocabulary-drift arguments. Better optimizer designs remain a distinct later question, without silently increasing this failed search's budget.

## Plain-language explanation

**Question.** Can the search now find the correct assignments using the richer score?

**Approach.** We kept its starting guesses and search budget fixed and changed only how it scores the guesses. The correct answers stayed outside its input.

**Findings.** Latin improved, English worsened, and no full message was correct. Usually the correct answer would score better, but the search never reached it. One newly found wrong answer also scores too highly.

**Limitations.** A better score on saved guesses does not guarantee a successful search or rule out other misleading guesses. These controls supply information that we do not yet have for Voynich.

**Next step.** Test whether several messages with the same hidden key provide enough evidence, with the score and search rules still fixed.

[Protocol](../experiments/E222_hidden_key_trigram_search_protocol_v1.md), all results, [audit](../results/E222/v1/validation.json).
