# E1228 — Does positional spelling help without the supplied first word?

Cycle 32 block 2 proposal. Freeze implementation and exact inputs
before new passes. See the
[decision](20261104_CYCLE32_UNSUPPLIED_FIRST_WORD_DECISION.md).
E1205 and E1226 gave both models the recorded first word. E1227
found that both still miss more than half of the exact tail masks.
E1150 and E1177 marginalized different projections under earlier
profile laws. This test asks whether the newer position-aware
spelling advantage survives on the full unspaced line.

Concatenate the original eligible EVA words without spaces, and
recover the grouped sequence from that string alone. Prove that
the exact E1182 codebook is uniquely decodable. The only proper
prefix pair is s/sh; h cannot begin a codeword, so only one parse
can survive at that choice. Check complete round trips and compare
to original grouped glyphs for verification. No original cut is
used for choosing the input units. This is a property of the
fixed transcription alphabet and admitted cohort, not of the ink.

Use the same original physical folds, POOLED_FULL and AGE_SEP
tail laws and stopping probabilities. For both models the first
word follows POOLED_FULL averaged uniformly over its previous-final
glyph states. This common normalized opening law supplies neither
the observed first word nor a fitted opening model. After any
candidate first word, pass its last glyph to the original tail law.
Use the unchanged E1205 shared Gamma and shifted Poisson law for
at least two tail words. Sum all compatible first cuts, tail cuts,
and tail counts under the original age cap. Evaluate full unspaced
glyph likelihood for the entire leaf. Preserve the selected cohort
and its at-least-three-word origin as a limitation.

Primary AGE_SEP over POOLED_FULL in bits per all observed grouped
glyphs, equal physical groups, 2,000 paired draws, seeds 1228000/1.
Require mean above .005 and positive lower bounds in both views
for OPENING_HIDDEN_ADVANTAGE. Otherwise MISSED. A gain means the
relative prediction advantage survives removing the observed
opening under this fixed common law. Retain the recorded first-cut
posterior as a diagnostic. For that event, combine its restricted
line likelihood by count with the full model's line count posterior
given the leaf, without supplying other lines' counts. This is not
a complete segmentation or meaning test.

One pass per view and phase on exact E1165 TRAIN frames and sealed
E1193, E1198 and E1205 numeric outputs. Check histories, line/group
identities, event digests, original count-fit parameters and roles.
Check that restricting to the recorded first cut recovers each
applicable original E1205 tail coefficient after removing the
common first-word probability. Preserve all original exclusions.
No raw or protected sources, new fit, historical work, images,
external access, or reopening of E1225.

Qualify normalized first-word mixture, exhaustive small-line
enumeration, exact support with a word-length cap, all-cut and
restricted-cut summation, and exact archive layout. Use different
forward and backward constructions in the two phases. Forecast
under 150 seconds and 32 MiB output per phase. Caps are 600 seconds
and 128 MiB output per phase. Preserve original partials and retire
unused passes without retries. This protocol opens no payload until
the code and source identities are frozen.
