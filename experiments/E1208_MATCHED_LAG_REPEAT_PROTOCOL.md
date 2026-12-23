# E1208 — Is the missing repeat probability specific to neighboring words?

Cycle 28 block 3. Registered before implementation and new input reads.

E1206 found too few adjacent equal tail words under AGE_SEP. E1207's immediate
copy route did not beat its two-back rival. The raw near/far match frequencies
alone do not reveal a deficit, because the no-copy law can predict different
rates at the two lags. Compute those rates exactly at the same target positions.
E1133 and E1173 concern page memory or cross-line recurrence, E1107 earlier
boundary memory, and E724 local junction shapes. No copy route or rate is changed.

Use the exact E1165 TRAIN frames and respective E1193, E1198 and E1207 numeric
outputs, one pass per file and phase. Frame hash history lookup missed the
bounded index. Manually reconcile those sources, E1206 and their closed uses.
Same grouping, eligibility, f2/f7 exclusions and physical folds. No protected
data, new fits, other corpus, raw text or images. Supply the first word's final
glyph and recorded tail count K. Check every outcome against the frozen E1207
identities and match counts. Both lags use the third through last tail word as
targets. No pair involving the supplied first word. All lines, including those
with K=2, stay in the denominators.

Use only E1206 AGE_SEP with the same spelling and stop factors. Let C(b,d,c)
be the probability that two words independently generated from previous-final
states b and d are identical and end in c. Compute C from the squared shared
suffix kernel and the two first-glyph paths. E1206's stochastic word-end
transition is T. The probability of adjacent equality is
`R1(b) = sum_c C(b,c,c)`. With one intervening word it is
`R2(b) = sum_(c,d) C(b,d,c) T(c,d)`. The latter charges the intervening word's
entire end-state transition. From a supplied first-word state, sum
`T^(j+1) R1` and `T^j R2`, respectively, for j=0 through K−3. This predicts
both repeat counts at the same observed opportunities without using any
observed tail word. No simulated text or count-law changes.

Audit the shared suffix forward, the contraction and matrix-power sums with
separate arithmetic. Qualify complete-word and intervening-word enumeration
on a small alphabet, diagonal extraction and exactly matched opportunities.
Primary `BOTH_LAGS_UNDERPREDICT` requires observed-minus-expected mean >.01
repeats per line and lower bound >0 at both lags in both witnesses. Otherwise
unresolved. The signed difference of residuals, NEAR minus FAR, is a separate
distance diagnostic. Report a directional distance effect only with absolute
mean >.01 and paired range excluding zero in the same direction in both
witnesses. No unregistered lag or selection if either criterion misses.
Use equal physical groups, 2,000 paired draws and seeds 1208000 plus view index.

Forecast under one minute per phase and 16 MiB output, hard caps 600 s and
128 MiB. Preserve partials and close consumed and retired passes without
retries. These are conditional mean adequacy checks on reused TRAIN, not a
decipherment, language inference, or identification of a writing process.
