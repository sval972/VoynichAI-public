# E1269 — Common averaging recovers the line-opening gain

## Plain language

The previous test predicted a line’s second glyph better in one
transcription when it averaged over nearby endings. This time we
kept the two spelling distributions fixed and changed only how
they were averaged. One version used other endings on the same
page. The other used the overall proportion of endings in y on
folios outside the target’s fold.

The common average beat the baseline that only used the first
glyph and word length in both transcriptions. It also scored
higher than the page average in both, but the difference was too
uncertain to choose between the two averages. The improvement
over the baseline can therefore occur without the target page’s
endings. This test leaves the smaller effect of page-specific
information open. It also leaves open how much of the common gain
comes from how the spelling probabilities were smoothed.

## Frozen evidence

Freeze `85b9f6c31e`. Joint and primary outcome `UNRESOLVED`,
independent `AUDIT_PASS`. All 221 ZL and 1,044 IT saved E1268
prediction vectors for each archived law were reconstructed exactly.
Newly scored populations include 203 and 1,039 targets across 29 and
41 physical groups. The two mixtures differ at 189 and 1,017 targets.
The 18 and five targets without an alternative page donor were
retained by identity and left out of all three score comparisons.

| Contrast, bits per target | ZL mean [95% group range] | IT mean [95% group range] |
| --- | ---: | ---: |
| PAGE minus COMMON | −.03708 [−.08824, +.00725] | −.01793 [−.05076, +.02177] |
| PAGE minus RESET | +.11502 [−.03266, +.24153] | +.11031 [+.03007, +.18153] |
| COMMON minus RESET | +.15210 [+.01611, +.28116] | +.12824 [+.04500, +.19797] |

The pairwise common-minus-reset gain passes the margin and sign
condition in both witnesses. The primary PAGE versus COMMON
contrast does not. The common mixture differs from reset in its
effective smoothing and context reweighting. This gain can be used
as a stronger predictive baseline for this population, while any
claim about page composition requires evidence beyond it. Reused
related TRAIN witnesses, supplied word length, and a retrospective
page comparison limit the result. No certified intermediate
breakthrough follows.

Six owned checks passed. Two exact derived TRAIN archive passes
closed. No original frame, geometry, or protected access. Producer
3.84 seconds, auditor 3.94 seconds. See [protocol](../experiments/E1269_PAGE_SPECIFIC_MIX_PROTOCOL.md)
and closure.
