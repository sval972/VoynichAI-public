# E1695 — Shared novelty regimes add no clear forecasting gain

## In plain language

We compared models whose unfamiliar-word forecasts agree for any
single word shape. They differ in where an unfamiliar vocabulary
can rise or fall together. One varies independently by shape,
another shares its variation across a page, and a third shares
it across pages in a physical group.

None improves the score by the declared margin. The physical-group
model gets closest to ZL's between-page association, but still misses
it and underpredicts unfamiliar words. The next study will isolate
whether removing line roles or changing alphabet smoothing weakened
the Voynich floor in the historical comparison.

## Frozen evidence

UNRESOLVED_NOVELTY_REGIMES, AUDIT_PASS 1.421e-14.
Freeze 33a651e9a48445d82841d56795a494937c69ee35.
There are 3,047/7,704 admitted words in 43/45 physical groups.
Within-page cross-shape pairs number 123,282/745,330 across
42/45 groups. Between-page cross-shape pairs number 127,799/
803,394 across 33/40 groups. All support gates pass.

| Gain in binary membership bits per word | ZL | IT |
| --- | --- | --- |
| PAGE minus SHAPE | −.005063 [−.010513,.000448] | +.000593 [−.000151,.001612] |
| GROUP minus PAGE | +.000285 [−.002237,.002679] | +.000682 [.000168,.001356] |

The ZL fitted amplitudes by fold are 0,.25,.5,.5,.75. Four
IT folds select zero and one .25. Both forward contrasts miss
the >.02 joint margin. SHAPE, PAGE and GROUP share the
whole within-shape membership law. PAGE and GROUP share
the whole single-page law. No identical spelling can drive
the tested cross-shape residual directly.

Observed novelty is 329.435/301.847 per 1,000. Generated
ranges of model means are 304.677–307.246 and 270.281–274.434.
ZL observed within-page residual product is 7.066 per 1,000
and GROUP gives 5.960. Its between-page residual product is
12.451 and GROUP gives 5.198. In IT the observed residuals
are −1.504 and −.160. Every law misses the joint panel.
These are predictions of stock membership and dependence
at supplied literal shapes and layout. They do not establish
a historical state, mechanism, language or meaning.

Two exact derived E008 TRAIN passes closed, each under 16 s
and 180 MB. The complete audit matches all 294 draw hashes.
No protected, raw, image, outside input, previous result
payload or native retry.
