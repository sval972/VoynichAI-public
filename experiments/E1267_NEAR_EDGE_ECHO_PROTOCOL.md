# E1267 — Fixed glyph matching at identical junction marginals

4 November 2026. Cycle 39 block 3. One producer and auditor pass per
exact E1165 EVA TRAIN frame. Both hash lookups miss the bounded index.
E1182, E1264 and E1266 document the population and previous exposure.
No raw, image, protected, historical or external input. Preserve
all prior scopes and outcomes.

Keep E1264's complete line-order classes, first and last words,
slot lengths and glyph endpoints, with the same 4,096 cap.
Use E1266's off-fold independent smoothed marginals p and q over
the penultimate and second glyphs at a fixed endpoint pair. A
junction with a one-glyph word contributes factor one in every law.
For inner glyphs a,b define the centered match score
R(a,b)=I(a=b)−q(a)−p(b)+sum_g p(g)q(g).

INDEPENDENT uses p(a)q(b). ECHO multiplies this by 1+R/2 and AVOID
by 1−R/2. R has zero conditional mean in each row and column.
Both laws therefore preserve exactly the same marginals, and
half-strength keeps all factors positive. ECHO increases the
probability of equality by half the independent mean of R squared.
AVOID reduces it by the same amount. This is a fixed contrast
with no fitted interaction coefficient. Multiply across junctions
and normalize over the same permitted line orders.

Require 30 mutable lines in eight groups, and 15 lines in six
groups where an interaction changes candidate relative weights,
in both views. If unsupported, record UNASSESSABLE_ECHO_SUPPORT
and no aggregate scores. Otherwise compare the three laws in
equal-group mean bits per line with 2,000 paired group resamples,
seeds 1267000 and 1267001. A law wins when it beats both rivals
by more than .05 and both lower ranges exceed zero in both
views. Otherwise UNRESOLVED. Retain all signs and dispositions,
with no tuning, subset selection or change to E1266.

Qualify exact margins and direction of equality change,
one-glyph and unseen-junction cases, fold isolation, a positive
control and real receipt serialization. Audit via independent
centering and order construction. Forecast under 45 seconds and
16 MiB per phase, caps 300 seconds and 16 MiB output. Preserve
partials and retire unused passes on failure. The comparison
supplies line inventory and junctions and uses related adaptive
TRAIN transcriptions. It provides no causal or linguistic reading.
