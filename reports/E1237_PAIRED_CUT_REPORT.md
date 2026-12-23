# E1237 — The paired test leaves transcription-specific cut preferences unresolved

## Plain language

We compared the two transcriptions on lines where they agree on
every glyph. We trained two versions of the same model on the
same physical lines, one with each transcription's spaces. Then
we asked whether either model favors its own transcription's
spaces on held-out lines where the spaces differ.

The models showed nearly the same preference on average. The
uncertainty range still allows an effect in either direction.
There were 470 lines with matching glyphs, of which 52 in 22
groups had different recorded spacing. That passed the minimum
support gate, but the observed effect was unresolved. This does
not decide which spacing better reflects the ink.

Next measure exact recovery when all word breaks, including the
first, are hidden. The earlier relative probability gain does not
tell us how often the model's top choice matches a recorded line.

## Frozen comparison

Freeze `3358b08cb1`. `UNRESOLVED`, independent `AUDIT_PASS`.
Equal-group mean bits per pair and paired 95% resampling ranges.

| Comparison | Mean | Range |
| --- | ---: | ---: |
| ZL mask minus IT mask under ZL fit | −.543197 | [−1.720629, .631480] |
| ZL mask minus IT mask under IT fit | −.561234 | [−1.707937, .599295] |
| Difference of the two contrasts, primary | .018037 | [−.170785, .202127] |

Neither direction nor practical equivalence passes. Each mask is
scored conditional on its own count. The comparison controls the
glyph string, group, fold, and matched training lines. It concerns
this selected same-string TRAIN cohort and two related witnesses.
It leaves both shared constraints and source-specific effects
open, and supplies no reading or certified breakthrough.

Four checks passed. Producer 1.69 s, auditor 2.31 s. Four exact
TRAIN frame passes closed. See the
[protocol](../experiments/E1237_PAIRED_CUT_PROTOCOL.md),
closure, and
[next decision](../experiments/20261104_CYCLE33_COMPLETE_MAP_DECISION.md).
