# E1219 — Which word edge matters when the following glyphs are known?

Cycle 30 block 4. Freeze before opening any new input pass. See the
[decision](20261104_CYCLE30_WORD_EDGE_CONTEXT_DECISION.md).

E1213 and E1215 found that distance from the word end improves the
prediction of interior glyphs given the two preceding glyphs. E1216
and E1217 constrain the stopping explanation. E1218's documented
historical abbreviation control favored the start in both readings.
Test whether the native end advantage survives when the same target
is predicted from the two following glyphs instead. If word-end
distance adds information from either side, END should beat START
with both contexts. If distance to the unseen edge adds the useful
information, switching sides should reverse which edge helps more.

Supply the same word length and score exactly the E1213 shifted
interior positions, with both edge distances in 3–7 and unequal.
Reuse the sealed E1213 left-context scores, including its pooled
comparison, without refitting or rescoring them. Fit the right-context
rivals on exactly the same physical training groups and matched
positions. For each target, right context is the two following glyphs
in reflected order, giving the same far and near slots as in E1213.
Fit the pooled prior on all positions with two following glyphs in
the word. Apply the same half-count, separable fitter, five strata
and four pseudo-visits per address as E1213. Scores remain conditional
on length and the supplied neighbors. No assertion about reading or
production direction follows from providing following glyphs.

Use one exact E1165 TRAIN frame and the corresponding sealed E1213
score and readiness outputs per view and phase. Frame hash lookups
missed the index. Reconcile E1165/E1182/E1213 records for exact source
identity, roles and exposures. Check every admitted identity and
clock digest, all exclusions, original folds, and the counts of
matched targets. Retain all original lines. No new protected,
historical, external, raw or image inputs. Old scopes stay closed.

Score equal physical groups with differing targets, 2,000 paired
draws, seeds 1219000/1. A directional advantage requires a mean
above .005 bits per differing glyph and a positive lower bound
in both transcriptions. END_BOTH requires END over START and POOLED
with both contexts. EDGE_REVERSAL requires END over START and POOLED
with left context, and START over END and POOLED with right context.
If neither passes, CONTEXT_INTERACTION requires the left END-over-START
effect minus the right effect to pass the same joint directional gate.
Otherwise UNRESOLVED. Retain all signed pooled, shifted and all-tail
effects, group counts and archived left scores.

Qualify reflection, same targets, no cross-word neighbors, tie and
outcome handling. Audit right context by separately indexing glyph
positions, refitting with the alternate E1213 arithmetic, and checking
every score and paired draw. Forecast under one minute and 16 MiB per
phase. Caps 600 seconds and 128 MiB. Preserve original partials and
retire unused passes without retries.
