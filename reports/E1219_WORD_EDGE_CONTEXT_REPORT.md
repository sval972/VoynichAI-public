# E1219 — The word-end advantage depends on which neighbors are known

## Plain language

The earlier spelling model counted from the end of a word and saw
the two glyphs before its target. We asked whether the end was still
more useful when the model saw the two following glyphs. Both versions
knew the length and predicted the same targets. We reused the earlier
scores and fitted only the new right-context models.

Switching which neighbors were supplied made the end less useful in
both transcriptions. The best point estimate switched to the start
in both, but the ZL uncertainty range did not establish a reversal.
The change between contexts passed the joint criterion. This makes
the earlier word-end result more specific. It concerns what one side
of a word tells us about the other. The next test will check whether
the change carries to the already evaluated leaves under the exact
standing authorization.

## Frozen result

Freeze `1f7e0604df`, `CONTEXT_INTERACTION`, independent `AUDIT_PASS`.
All 2,137 lines, 86 witness-specific physical groups and 3,108/6,808
ZL/IT differing targets retained. Values below are equal-group bits
per differing glyph with paired ranges.

| Witness | END over START with preceding glyphs | END over START with following glyphs | Change, preceding minus following |
| --- | ---: | ---: | ---: |
| ZL | .039780 [.006072, .070714] | −.034120 [−.073111, .009066] | .073900 [.010569, .131719] |
| IT | .048188 [.020904, .073412] | −.048887 [−.088607, −.011970] | .097075 [.049783, .140909] |

Both right-context clocks beat their pooled comparator in both views.
The result meets neither END_BOTH nor EDGE_REVERSAL. Holding targets
and length fixed constrains a context-independent interpretation of
the end-distance effect. Prediction with following glyphs supplies
information that a left-to-right process would not have at emission.
The comparison establishes neither reading direction, morphology,
historical production, nor language.

Four source-free checks passed. The independent audit indexed the
reflected glyphs and verified the clock digests, fit counts, scores,
and group draws. Producer 14.23 s, auditor 17.85 s. Four exact derived
TRAIN frame passes and eight numeric archive passes closed. See the
[protocol](../experiments/E1219_WORD_EDGE_CONTEXT_PROTOCOL.md),
results and closure.
