# E1718 — The clock score recovery carries to the exact reused roster

## In plain language

We trained on all eligible training groups, then scored words
on the same previously used pages covered by the standing
permission. Changing only run length improved the forecasts
in both transcriptions, including for unfamiliar i-run words.
The separate replacement of surrounding spelling continued
to account for the earlier loss.

The reuse supports the distinction on these specific pages.
They have already been analyzed, and no generation was tested
here. The next experiment was chosen before either ledger was
opened. It will test familiar and unfamiliar complete spelling
rates using TRAIN alone.

## Frozen evidence

REUSED_CLOCK_RECOVERY, scaffold limitation also passes,
AUDIT_PASS 1.421e−14. The full TRAIN fit precedes every
protected pass. Both projections reproduce 307/702 lines,
2,022/5,130 words and all 17 allowed groups. Complete
word bits are weighted equally over physical groups.

| Witness | Panel | Words | CLOCK_ONLY − BASE [range] | CLOCK_ONLY − BOTH [range] |
| --- | --- | ---: | --- | --- |
| ZL | CLASS | 443 | +0.47687 [0.23235,0.74463] | +2.20927 [1.49975,2.86862] |
| ZL | FULL | 2,022 | +0.06209 [0.03113,0.09086] | +0.35690 [0.23678,0.49099] |
| ZL | NOVEL | 536 | +0.13528 [0.04919,0.22067] | +1.17691 [0.79917,1.59242] |
| ZL | NOVEL_CLASS | 112 | +0.91643 [0.38375,1.48329] | +5.98268 [4.37818,7.60122] |
| IT | CLASS | 1,149 | +0.28660 [0.14839,0.43254] | +1.82107 [1.26182,2.41749] |
| IT | FULL | 5,130 | +0.04537 [0.02385,0.06992] | +0.34607 [0.22275,0.47871] |
| IT | NOVEL | 980 | +0.12990 [0.06804,0.19666] | +1.47489 [0.95054,2.04780] |
| IT | NOVEL_CLASS | 229 | +0.84476 [0.48470,1.18990] | +7.57001 [6.18752,8.85235] |

The fresh novel-class terms retain their original distinction
before applying shared memory.

| Witness | Clock factor [range] | Scaffold factor [range] |
| --- | --- | --- |
| ZL | +0.97738 [0.45042,1.54801] | -6.24030 [-7.78568,-4.65743] |
| IT | +0.89948 [0.53315,1.24851] | -7.84883 [-9.15430,-6.46193] |

All models retain exact outside-class equality. The target class,
width and scaffold were withheld from all queries. The training
fit uses all eligible TRAIN words, whereas E1717 used outer
folds. Reused scopes and the protected design quarantine remain
explicit. No fresh confirmation, generation adequacy, physical
unit, language, meaning or certified intermediate breakthrough.

Four exact protected and two derived TRAIN passes closed, under
four seconds and 99 MB per phase. No raw, images, STA, other
VAL, FINAL, provider TEST, outside access or retry.
[Protocol](../experiments/E1718_REUSED_CLOCK_FACTOR_TRANSPORT_PROTOCOL.md),
closure and
[independent preselection](../experiments/20261107_POST_E1718_TRAIN_PRESELECTION.md).
