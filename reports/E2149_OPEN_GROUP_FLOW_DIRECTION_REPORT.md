# E2149. Direction survives minimum balancing of open word paths

## In plain language

The earlier comparison counted how the fragments in
a word follow one another. To make the counts balance
mathematically, it joined the end of each word back
to its beginning. Nearly half the fitting windows
came from that counting convention.

The new method starts with only the observed links
inside words. It pools the imbalances and adds the
smallest amount needed to make them balance, without
linking the particular ends of each word. This uses
about one fifth fewer added transitions in ZL and
one quarter fewer in IT. The directional predictor
still beats its reversible counterpart in both
readings, including on previously unfamiliar words.

The strongest other directed spelling benchmark
still does better. All the fitted models still miss
the observed repeat rate. The next study will force
the directed and reversible predictors to have the
same frequencies of ordered adjacent pairs. That will
test what the order of triples adds beyond the pairs.

## Frozen evidence

**DIRECTION_SURVIVES_MINIMAL_POOLED_BALANCE**.
Both completed flows use the same original open
triples, role-specific smoothing prior and complete
word calibration. The total added mass attains the
exact pair-state imbalance minimum. Summed across
the original five folds and roles, the counts are

| View | Actual open triples | Added by each word's wrap | Added by minimum pooled completion | Reduction in added mass |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | 44,096 | 39,776 | 31,235 | 21.47% |
| IT EVA | 106,392 | 100,716 | 76,292 | 24.25% |

The completed minimum flow still contains about
41% added mass before smoothing. The smoothing
strength and prior are the same in both completion
routes. Both starts and stops and the calibrated
width and known/vocabulary masses stay fixed.
No model is given the actual next word length.

| Equal-group bits per held word | ZL [paired range] | IT [paired range] |
| --- | --- | --- |
| Minimum directed over reversible, full | +.14926 [.11055, .18982] POSITIVE | +.19361 [.16291, .22476] POSITIVE |
| Minimum directed over reversible, unfamiliar | +.48386 [.37273, .58401] POSITIVE | +.69612 [.61935, .77641] POSITIVE |
| Minimum directed over CAL_CLOCK, full | +.41756 [.29723, .52873] POSITIVE | +.27829 [.18017, .37568] POSITIVE |
| Minimum directed over CAL_CLOCK, unfamiliar | +.35866 [.11897, .61535] POSITIVE | +.38500 [.07235, .66885] POSITIVE |
| Minimum directed over wrapped directed, full | +.01791 [−.01083, .04384] OPEN | +.02183 [.00599, .03599] OPEN |
| Minimum directed over wrapped directed, unfamiliar | +.06499 [−.04346, .17739] OPEN | +.06194 [−.00261, .12084] OPEN |

The full and unfamiliar rosters reproduce all
5,000/12,676 and 1,300/2,557 words of the established
strict comparisons. In full IT, the pooled-versus-
wrapped directed deletion minimum is .01971, below
the .02 rule. The original noncyclic directed model
wins over the new direction model in all four cells.
The typed second-order model also wins in both
unfamiliar cells and in IT full. The joint test
establishes continued directional information under
a different necessary balance construction. It does
not establish improved generation.

The shared novelty rates are within the practical
equivalence checks. Every model underpredicts exact
same-role returns. For DIR_MIN the residual is
+1.430 percentage points in ZL and +1.018 in IT.
These compare conditional same-page one-step
probabilities using the previously recorded word.
No generated tape was used. The fit has known
transcribed fragments and shared corpus exposures.
There is no independent intermediate breakthrough,
confirmed historic unit or interpreted text.

## Verification and closure

Both exact strict E008 phases close. Producer 33.940 s,
auditor 33.849 s and maximum difference 7.390e−13.
Independent open counts, finite rational balance
solutions, reversal equivariance and every held group
summary replay pass. Encoded output is 510,708 bytes.
Both full owned pipelines and 84 regressions pass.
No protected, historical, raw, image or external
source entered.

[Protocol](../experiments/E2149_OPEN_GROUP_FLOW_DIRECTION_PROTOCOL.md) |
Closure
