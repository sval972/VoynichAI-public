# Cycle 31 — Does edge distance help when both neighboring sides are known?

E1219 found a TRAIN change in the word-edge contrast when the predictor
saw preceding rather than following glyphs. E1220 estimates the same
directional change on reused leaves but misses its joint interval criterion.
Separate one-sided predictors cannot tell whether the missing information
lies in the opposite neighbors or extends beyond them.

## Selected comparison

Use both preceding and both following glyphs inside the same word, at the
original E1213 matched positions and word lengths. Fit a normalized
two-sided reference on eligible TRAIN with physical-group folds. A feasible
reference combines the two conditional glyph laws from each neighbor pair
by multiplying their probabilities, dividing out the shared target prior,
and normalizing over glyphs. Fit all three terms on the same matched events
with one frozen smoothing rule. This is an explicit model of separate
contributions from the two sides given the target.

Compare the pooled two-sided law to two alternatives with identical
capacity that use distance from the start or end. Each adds the same
kind of position-dependent glyph weight before normalization. Both know
word length and use the same reflected fitting and scoring positions.
If the edge-distance effects merely supplied information from missing
neighbors, adding either position to the two-sided law should give
little additional predictive value. A positive result supports edge
information beyond this specified two-sided reference. It could also
expose missing interactions between the two sides. Neither result
assigns meaning or a reading direction.

Before a new input pass, freeze the exact conditional law, smoothing,
support and joint positive or equivalence criteria. Check that the
reference and both alternatives are normalized and use the same
target counts. Preserve E1213, E1219 and E1220, with no refits of
their old estimators or repeated reused-VAL passes. A saturated
four-flank frequency table is a deferred alternative because of its
support and shrinkage dependence. E1114 tested fixed spelling
remainders across word boundaries and lacked support. It supplies
neither an answer nor permission to coarsen that grid. This design
concerns interior glyphs, with eligible TRAIN only. No new raw,
historical, image, external, or protected inputs.
