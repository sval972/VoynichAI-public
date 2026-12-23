# E1425 — The shared-side q-count gain survives the tested Currier adjustment

4 November 2026. Cycle 70 block 5. Freeze `560b040ce8`.
UNRESOLVED attenuation. SIDE_GAIN for the adjusted forecast.
Independent AUDIT_PASS.

## Plain-language account

We tested whether Currier A/B accounts for the tendency of
separate runs on one folio side to have related `q` counts.
We used the same labeled lines for both forecasts. One pooled
examples across Currier groups. The other added Currier-specific
examples to each local context. For each forecast we compared
sharing a state across a side with using separate run states.

Sharing a side state improved predictions in both transcriptions
after the tested adjustment. But the Currier-aware forecast
did not improve independent-run prediction. It scored worse on
average in both transcriptions. The result therefore shows that
the shared-side gain survives this particular adjustment. It
does not rule out a better Currier adjustment explaining some
of the gain.

The next candidate should test a simpler Currier adjustment
that shifts the overall odds across local contexts. Evaluate
its independent-run predictions before interpreting how the
side gain changes.

## Evidence

Scores are equal-physical-group bits per additional run, with
paired resampling ranges.

| Witness | Pooled side gain | Adjusted side gain | Reduction in side gain | Adjusted minus pooled independent runs |
|---|---:|---:|---:|---:|
| ZL | +.019458 [.003257, .036450] | +.018481 [.001515, .036912] | +.000977 [−.001906, .003544] | −.068332 [−.140646, −.012039] |
| IT | +.067327 [.010865, .129091] | +.066005 [.009066, .126803] | +.001322 [−.005217, .007775] | −.157749 [−.354736, .006605] |

Both support gates passed. The panel contained 647 ZL and 1,551
IT labeled lines, with 2,762 and 7,868 opening targets. It
included 343 and 259 additional runs. The adjusted residual
met the registered gain criterion in both views. The attenuation
criterion failed. The E1423 audit remains failed. This new
comparison independently builds a matched labeled panel and
uses audited geometry. The result narrows the tested forecast
explanations and falls short of an intermediate breakthrough.
It leaves layout, vocabulary and other persistent properties open.

## Verification

Direct versus subtractive fitting, floating versus exact count
coefficients, and forward mixture versus backward likelihoods
agreed. Owned checks verified excluded labels, cohort isolation,
single-run marginal equality and JSON round-trip structure.
All 2,257 original line identities and 1,439 original links
were checked. Eight sealed TRAIN passes are closed.
