# E2088 — Longer context helps choose the next sign and decide when to stop

## In plain language

In the same Voynich words, we gave each model exactly
the same odds for word lengths. We separated two jobs
for the model's longer memory. It can help choose which
sign comes next, and it can help decide whether the word
ends. We built models that give longer memory to only
one job or to both. The fuller model scores entire
words better in both transcriptions than either model
with just one change. Improving the next sign accounts
for the larger gain across all words.

On unfamiliar spellings, the extra stopping information
still helps both readings. The further benefit from
next-sign information is uncertain in one reading.
All five independent forecasts still predict too few
same-role repeats. Next ask whether the results survive
when the model groups typed signs into the documented
reversible units and every model forecasts the same
visible typed word.

## Frozen comparisons

**BOTH_CONTEXT_COMPONENTS_CONTRIBUTE**. Held original
typed noninitial words, grouped by physical fold and
role, with an exact shared CAL_CLOCK width marginal.
All four sign-history laws use the same start
distribution. Two crosses share one of the stop/choice
parts with the full trigram and leave the other at first
order. No model receives the actual held length.
All results in bits per word with equal physical-group
weight, 2,000 paired group resamples and every group
deletion. Full support is 5,000/12,676 words and
43/45 physical groups respectively.

| Complete-word contrast | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Next-sign choice, with longer stop history | +0.66912 [+0.56463, +0.76773] POSITIVE | +0.74690 [+0.66458, +0.82451] POSITIVE |
| Stopping, with longer choice history | +0.14069 [+0.09442, +0.19467] POSITIVE | +0.14238 [+0.10627, +0.18160] POSITIVE |
| Longer choice history alone | +0.67785 [+0.57387, +0.77269] POSITIVE | +0.74849 [+0.66963, +0.82148] POSITIVE |
| Longer stop history alone | +0.14941 [+0.10515, +0.20009] POSITIVE | +0.14396 [+0.10727, +0.18633] POSITIVE |
| Choice alone − stop alone | +0.52844 [+0.40152, +0.64709] POSITIVE | +0.60453 [+0.50156, +0.70819] POSITIVE |
| Full order two − order one | +0.81854 [+0.71708, +0.91133] POSITIVE | +0.89086 [+0.81767, +0.96402] POSITIVE |
| Full order two − CAL_CLOCK | +0.50773 [+0.39769, +0.61196] POSITIVE | +0.40163 [+0.30189, +0.49636] POSITIVE |

On 1,300 and 2,557 realized off-fold unfamiliar words,
the incremental results are as follows. These are the
same probability forecasts on a selected diagnostic
subset.

| Unfamiliar whole-word contrast | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Next-sign choice, with longer stop history | +0.06287 [−0.07083, +0.20749] OPEN | +0.27170 [+0.11607, +0.43829] POSITIVE |
| Stopping, with longer choice history | +0.13105 [+0.03252, +0.23848] POSITIVE | +0.16957 [+0.07735, +0.25736] POSITIVE |
| Longer choice history alone | +0.06769 [−0.07468, +0.19228] OPEN | +0.26383 [+0.09802, +0.44326] POSITIVE |
| Longer stop history alone | +0.13587 [+0.03994, +0.24215] POSITIVE | +0.16171 [+0.07318, +0.24577] POSITIVE |
| Choice alone − stop alone | −0.06818 [−0.22012, +0.09066] OPEN | +0.10212 [−0.09419, +0.31274] OPEN |

## Absolute checks and limits

CAL_CLOCK alone achieves unfamiliar-mass equivalence
in both transcription views. ORDER2 reaches IT
equivalence and is open in ZL. CHOICE2 is open in
both, and STOP2 and ORDER1 overpredict unfamiliarity
in both at the five-percentage-point margin. The
observed same-role exact repeat rates are 1.792% and
1.404% on 4,741 and 12,388 positions. All five laws
underpredict repeats in both views. CHOICE2 gaps are
1.426/1.017 percentage points and ORDER2 gaps
1.423/1.021 points, each above the .5-point margin.

The choice and stop contributions may capture orthographic conventions,
unit grouping, or another kind of learned local
dependence. Their tested contribution does not
identify a physical stopping rule or reveal meaning.
The E2086 cohorts and original transcriptions are
reused. No independent confirmation, language or
certified intermediate breakthrough follows.

## Verification and closure

Freeze `fbb3c7f9e01c9a488708d07527ef299b5e1b254a`. Producer SHA256
`444c34d3e14cab093b514146439f6f53f0d5a7d65430cf0e972a40844ca5d18d`. Exact small alphabet planted choice
and stop effects, complete role and held-fold checks,
two independently computed width recurrences and
original E2086 endpoint means reproduced. Numerical
audit agrees within 8.171e−14. Producer 12.071 s,
auditor 13.512 s, peaks under 149 MiB and 7,085,189
decoded result bytes. Two exact strict E008 passes
close. No rewritten inputs, protected, raw, images,
external source or old result body read.

[Protocol](../experiments/E2088_TRIGRAM_CHOICE_STOP_PROTOCOL.md) |
Closure
