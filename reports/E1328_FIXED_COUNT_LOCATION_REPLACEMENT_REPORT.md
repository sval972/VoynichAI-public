# E1328 — Replacing most fitting lines at fixed face counts left the effect unresolved

4 November 2026. Cycle 51 block 3. Freeze `2085650c73`.
Primary outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

When the two families trained on the same manuscript locations, the
earlier difference between them shrank. We asked whether the IT family
would recover its preference for detailed continuation if we swapped in
locations available only in IT. Each manuscript face kept the same number
of fitting lines, the same class membership and the same held-out queries.
We could replace 611 of 679 lines across 42 groups and 80 faces.

The estimated change was small in both transcriptions, and the uncertainty
ranges included gains and losses. This replacement did not restore the
earlier continuation advantage under the preset rule. The ranges were too
wide to establish practical equivalence. The result leaves open whether
training on more distinct lines within the same faces would restore the
advantage. That is the next comparison to screen, while holding the
consensus labels and queried locations fixed.

Line counts stayed equal, while the replacement samples contained about
6–8% more glyphs per fitting fold. This limits interpretation about
training volume. The test compares fixed statistical rules on two
transcriptions of one manuscript. It identifies no historical cause,
decipherment, or intermediate breakthrough.

## Frozen results

The effects below are replacement minus common-location IT-fit
continuation gain, in bits per line with equal physical-group weight.

| Observations | Mean | Central 95% group-resampling range | Pooled | Negative groups |
| --- | ---: | ---: | ---: | ---: |
| ZL | .055038 | [−.223939, .316957] | .078556 | 19 |
| IT | −.005117 | [−.283460, .259618] | .032415 | 20 |

Continuation minus onset under the replacement IT fit was −.035742 and
−.195315 under ZL and IT observations, versus −.090780 and −.190198 under
the common-location IT fit. E1326's original fit-family differences,
.381127 and .367203, provide descriptive context. The present comparison
is a different intervention. All 679 query locations in 43 physical
groups were retained, with the same exact tail lengths, latent first
word and shared per-group class integration.

## Verification and closure

Independent selection, fit-margin, normalization and scoring paths
agreed on the selected and displaced identities, all group scores and
paired draws. Face quotas, excluded folds and exact class priors match
the common-location reference. Forty source-free tests passed. Producer
time was 31.40 seconds and audit time 19.54 seconds. The compressed
numeric and identity packets occupy 298,212 bytes.

All ten exact derived TRAIN passes are closed. No original annotations,
raw or protected material, images or external sources were used. Weekly
allowance measured 48% used and 52% remaining. The secondary window was
unavailable.
