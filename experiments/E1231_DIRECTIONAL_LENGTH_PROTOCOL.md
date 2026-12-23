# E1231 proposal — Separate line-length and glyph-sequence prediction

Cycle 32 block 5. See
[the decision packet](20261104_CYCLE32_DIRECTIONAL_LENGTH_DECISION.md).
Freeze code, checks, exact pass identities and resource bounds before
reading any study input.

Use E1230's pooled law in each direction. Reuse the original forward
emission table and matched stopping counts. Recreate the reverse law
on exactly the original fitting groups with the same fitting recipe.
Use the original common opening mixture in each direction and the
same E1205 count fit for both. Use each observed line length in
grouped units, independent of the location and number of its cuts.
Keep all original identities, exclusions and physical groups.

For a word of length l let B[l,p,g] be the probability of that length
and last glyph g given the preceding word's last glyph p. Sum over
all possible glyphs before the last one. Force stop at the original
age cap. For each length and tail count, sum over all ways of composing
that length from the opening and subsequent words, keeping the word
transition dependence through B. Integrate all compatible tail counts
under the original shared Gamma law at leaf level. The observation
probability P(length vector) is in the same model as the archived
P(complete unspaced glyph sequences). Subtract the log normalizer to
obtain the conditional glyph likelihood. Check normalization,
reachable support, and that the likelihood of an individual sequence
never exceeds the total likelihood of sequences of that length.

The primary contrast is reverse minus forward conditional glyph
likelihood, in bits per whole-line grouped unit, weighted equally by
physical group. Use 2,000 paired group resamples, seeds 1231000 and
1231001. Both witness means above .005 and both lower bounds above
zero give REVERSE_GLYPH_GAIN. Both means below −.005 and both upper
bounds below zero give FORWARD_GLYPH_GAIN. Both intervals within
[-.003, .003] give CONDITIONAL_EQUIVALENCE. Otherwise UNRESOLVED.
Report the raw and length-only components and all paired ranges.
The conditional contrast answers whether the raw result depends on
length accounting in these particular models. It cannot determine
reading direction, decide which edge treatment caused a difference,
or establish a historical mechanism.

Independently compute word-length/final-glyph mass and compose length
spectra in opposite orders. Compare both constructions with complete
small-alphabet word and line enumeration and multi-line Gamma mixing.
The producer and audit use their own matched frozen archives. Reuse
only exact derived TRAIN E1165 frames and necessary phase-matched
E1193, E1205 and E1230 archives. No new raw source, image, external
access, protected payload, or reopening of previous experiments.
Preserve any failure and retire remaining passes without retry.

One pass per view and phase for each named input. Both frame hash
queries returned UNKNOWN_IN_INDEX_COVERAGE. Exact identities and
prior TRAIN exposure are manually reconciled from E1182, E1193,
E1205 and E1230. The scope is adaptive TRAIN. Require every
compatible length/count coefficient to be positive and finite
with no mass on impossible counts. The frozen maximum is 512
grouped units per line. A source-free 256-unit benchmark took
under a second for each kernel and spectrum construction.
Forecast under 150 seconds and 32 MiB output per phase, with
caps of 600 seconds and 128 MiB.
