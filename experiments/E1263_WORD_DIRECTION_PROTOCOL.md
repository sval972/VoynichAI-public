# E1263 — Reversal symmetry and directional smoothing in fixed-edge words

4 November 2026. Cycle 38 block 4. One pass per view and phase on the
corresponding E1255 output ledgers. Four literal hash queries miss the
bounded index. Earlier E1255 and E1258 records identify the reused
TRAIN population. No source frame, raw transcription, external,
historical, image or protected input.

Keep E1255's entire fitting population of noninitial words. In each
original variable class retain the alternatives with the observed
second and penultimate glyphs. They already share the first and last
glyphs, length and exact directed bigram counts. Fit on the other
four physical folds, counting both orientations of the same words.
Record fixed-edge singletons but score only variable restrictions.

All laws use the same trigram counts and four pseudo-events per
context row. SYMMETRIC spreads these evenly over the E1182 alphabet.
LEFT spreads them according to the forward smoothed bigram row for
the latest glyph. RIGHT uses that construction after reversing the
training and candidate strings. The initial bigram factor uses
the E1258 half-count smoothing and is constant within a restricted
class in its own direction. Use separately normalized class masses.

For every candidate, verify the full-path normalization against the
trigram numerator product. Forward context-pair counts equal the
whole word's directed bigram counts minus the final pair. In reverse
they are the reversed counts minus the original first pair reversed.
Those adjustments are fixed in every class. Row denominators and
the initial factor therefore cancel in either direction. Reversing
each trigram leaves its fitting count unchanged, and the symmetric
pseudo-event term is unchanged. The two symmetric normalized laws
must agree exactly on every restricted class. Directional bigram
smoothing may change numerators. The auditor uses full path products
and independently verifies the cancellation.

Require 30 variable words in at least 12 original classes and eight
physical groups per view. Otherwise UNASSESSABLE_DIRECTION_SUPPORT.
Score LEFT versus RIGHT and both against SYMMETRIC in bits per word,
with equal physical groups and 2,000 paired draws seeds 1263000/1.
A law wins if it beats both rivals by more than .02 with both lower
ranges above zero in both views. Otherwise UNRESOLVED. Separately
record whether directional variants differ and their maximum total
variation. Equality of the symmetric laws is exact, not a null test.

No result gives historical reading direction. Scope is the given
fixed edges and transitions, related transcriptions, and adaptive
TRAIN. Qualify exact reversal, distinct directional priors, fold
isolation, support and the actual receipt JSON path. Forecast
under 45 seconds and 16 MiB per phase, caps 300 seconds and
16 MiB output. Preserve partials and retire unused passes.
