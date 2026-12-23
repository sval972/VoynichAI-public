# E843 precision implementation note, before qualification or actual results

The preregistered producer result precision remains100decimaldigits. Direct
expressions1-(1-p)^W and1-exp(-E) subtract values close to1, so internal evaluation
uses guard precision `120+(r-1)*len(str(m))`, determined solely by declared integer
parameters, then rounds stored results to100digits. This is134workingdigits for
both actual alphabet specifications. It is not chosen from observed probabilities.
The absorbing-state result itself uses100digits as registered. The separate
reference uses directed90digit interval arithmetic/exact rational series.

This note is written before source-free qualification and before any actual14cell
calculation. It clarifies internal numerical implementation without changing
cases, model, source interpretation, predictions, thresholds, printed rounding
policy or original scientific gates. Original protocol/preregistration bytes stay
unchanged. Include this note and exact code in the prospective code freeze.
