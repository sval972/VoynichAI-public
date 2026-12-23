# E1232 — A word-free model also scores the lines better in reverse

## Plain language

The preceding experiment found that a word-based model predicted
unspaced glyph sequences better in reverse, even after giving both
directions the line lengths. Here we compared it with a model that
uses only the two preceding glyphs. The new model sees no word
breaks during fitting or scoring. Both directions got the same
amount of training material and each evaluated line's length.

The word-free model also scored the lines better in reverse. Its
gain was smaller in both point estimates, but the difference was
uncertain in ZL. This shows that the reverse score advantage can
appear even in a model with no concept of words. Whether the word
model adds a further directional advantage remains unresolved.
The next comparison will check whether the simple model's gain
comes mainly from predicting the edge pairs, or also from how the
edge counts change fitted probabilities for interior pairs.

## Frozen comparison

Freeze `9860f11790`. `UNRESOLVED`, independent `AUDIT_PASS`.
Equal-group mean bits per grouped glyph with 2,000 paired draws.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Word model reverse minus forward | .032091 [.017700, .047650] | .030688 [.021777, .039411] |
| Continuous reverse minus forward | .017219 [.004009, .029519] | .009393 [.002315, .016437] |
| Word minus continuous reverse gain, primary | .014873 [−.004035, .035483] | .021295 [.010008, .033343] |
| Forward word minus continuous | .004763 [−.016079, .026071] | −.007546 [−.019049, .003817] |
| Reverse word minus continuous | .019635 [.004609, .036972] | .013749 [.003618, .024109] |

The joint asymmetry and equivalence criteria both miss. The absolute
reverse word scores beat the corresponding continuous scores on the
prespecified secondary comparisons. This does not isolate a causal
role for words, since the fitted models also differ in their starting
states, parameter tying and training inputs. The same 2,137 lines
and 86 witness-specific groups remain. The transcriptions are related
and the TRAIN cohort has been used adaptively. This comparison does
not determine reading direction, meaning or a certified intermediate
breakthrough.

Ten checks passed. The independent pass counted and scored glyphs
by a separate construction and matched the complete outputs.
Producer 4.74 s, auditor 5.56 s. Four exact TRAIN frame passes and
four numeric archive passes are closed. See the
[protocol](../experiments/E1232_WORD_FREE_DIRECTION_PROTOCOL.md),
closure and
[cycle review](RESEARCH_CYCLE32_SYNTHESIS_20261104.md).
