_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1607 — Immediate neighbors account for most sign orientation information

## Plain-language account

We asked whether two signs near a masked position predict its spelling
better than two signs farther away. The task was still to choose between
the same two orientations inside a word. One forecast saw each position's
immediate neighbors. A matched forecast saw two signs around the other
masked position. We also kept the earlier forecast that used the full
masked word.

The immediate-neighbor forecast beat the distant forecast by about
0.32–0.39 bits per choice, and by more on words with neither candidate
seen in fitting. Giving the whole masked word improved the averages
by less than .002 bits, within the frozen tolerance. This points to
immediate context as the main source of the tested predictive advantage.

The test uses literal transcription signs. A swap could split or
reassemble a documented multi-character unit. The next comparison can
test whether the result survives when the same swap exchanges two
complete units under both fixed grouping conventions.

## Frozen results and verification

`IMMEDIATE_CONTEXT_SUFFICIENT_AT_MARGIN`, `AUDIT_PASS`, freeze
`2696d57ff40e8881050155122590473905113657`. Group-balanced log2 gains
per binary orientation with descriptive fixed-data group ranges.

| Witness and cohort | Near minus Remote | Full minus Near |
|---|---:|---:|
| ZL, all | +.316049 [.260683, .380994] | +.001702 [.001251, .002167] |
| IT, all | +.388388 [.308461, .485074] | +.001648 [.000594, .003144] |
| ZL, both words unfamiliar | +.467306 [.386378, .555553] | +.001346 [.000712, .002059] |
| IT, both words unfamiliar | +.714638 [.532068, .962446] | +.001161 [−.000827, .003514] |

All source lines retained. The test scores 1,838/4,312 choices in
42/45 groups and 788/1,624 where both complete spellings are unseen,
in 41/45 groups. Another 1,297/3,227 length-five choices remain
excluded under the disjoint-context rule. FULL reuses the exact
E1606 probability, with no change in its fitting or original result.
The measured sufficiency is limited to these candidate menus and
this local-versus-distant comparison. It establishes no historical
alphabet, mechanism of writing, language or certified breakthrough.

All exact forecasts and source identities agree. Maximum resampling
difference 5.552e-16. Runtime 2.879 and 3.455 seconds, peak working
set below 162 MB. All four new TRAIN passes closed. No raw, protected,
