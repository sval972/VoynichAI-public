# E1714 — Calibrated fresh spelling helps prediction and overshoots unfamiliarity

## In plain language

We gave two models the same chance of generating a spelling
pattern they had never seen in that position. One built the
outside spelling letter by letter. The other joined complete
beginnings and endings learned from fitting words. Both
forecasts improve over the earlier rigid-copying model.
The learned beginnings and endings help e in both transcriptions.
The corresponding i comparison remains unresolved.

The old model generated too few unfamiliar words. Both
calibrated models generate too many. A pattern can be new to
one line position and familiar elsewhere. The next study will
separate reuse across positions from genuinely new construction.

## Frozen evidence

UNRESOLVED_FRESH_COMPOSITION for i, PARTS_COMPOSITION_ADVANTAGE
for e. No joint generated model. AUDIT_PASS 1.421e−14.
The table gives PARTS minus OPEN on role-unseen scaffolds,
equal-group bits per complete word and paired ranges.

| Sign | Witness | Words | PARTS − OPEN |
| --- | --- | ---: | --- |
| i | ZL | 246 | +0.06111 [-0.86037,+1.35331] |
| i | IT | 494 | +0.05160 [-0.76073,+0.90922] |
| e | ZL | 566 | +5.18377 [+4.33042,+6.07863] |
| e | IT | 998 | +3.02692 [+2.05487,+3.94328] |

Both calibrated models beat BASE on full i and e scores in
both views. OPEN minus BASE is +.46252/.63458 for i
and +.90150/.89822 for e. Common widths and memory decisions
are reproduced for all generated cohorts. The generated rate
of off-fold unfamiliar complete spellings is below native for
BASE and above native for OPEN and PARTS throughout.

| Sign | Witness | Observed | BASE | OPEN | PARTS |
| --- | --- | ---: | ---: | ---: | ---: |
| i | ZL | 0.29890 | 0.18839 | 0.41993 | 0.40943 |
| i | IT | 0.19991 | 0.15622 | 0.36008 | 0.34919 |
| e | ZL | 0.26427 | 0.15155 | 0.47064 | 0.42343 |
| e | IT | 0.24450 | 0.15375 | 0.36381 | 0.33462 |

The role-unseen diagnostic improves under calibration. In i IT
and e IT it clears the finite range and margin. The full-word
novelty criterion still fails for both calibrated models in all
views. For i IT, new calibration also lowers repeats and
within-line stretches below their checks. The nested inner stocks
hold out an extra fold and contain less material than the outer
stocks. This difference remains an explanatory candidate.

The original invented audit passed in 124/130 seconds. A
prospective acceleration failed its concentrated fallback check
and was preserved. The frozen original sampler ran in 15.4/17.0
seconds under 99 MB. Two exact TRAIN passes closed. No raw,
images, protected, outside access or retry. The single-run
class and layout remain supplied. No physical code, language,
meaning or certified intermediate breakthrough.
[Protocol](../experiments/E1714_FRESH_SCAFFOLD_COMPOSITION_PROTOCOL.md)
and closure.
