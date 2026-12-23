_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E072 - Tenfold search budget with a fresh evaluation interval

Frozen2026-09-24 after E071, before new optimizer runs or evaluation-token selection. Adaptive method development, not independent confirmation of a previously successful model.

## Prediction and single change

E071 known true keys score better than selected Arabic/Hebrew keys. A larger search budget may escape their local optima; improvement is not guaranteed. Register exactly50,000 annealing proposals instead of5,000. Four starts, temperature endpoints20 and0.2, maximum25 greedy steps, all RNG seeds, initializations, cipher permutations, fitting words and3,000-word LEV estimation requests remain unchanged. Temperature interpolation spans the longer run; this changes both number of proposals and cooling speed, so describe it as a schedule-budget intervention, not a same-prefix continuation. No subsequent setting changes inside this study.


## Selection and evaluation

Select best start by estimation bag hits, tie lowest start. Freeze selected keys, settings and output hashes before reading/materializing evaluation NUM/DEU eligible positions5000:6000 for each view. Use E055 normalization/eligibility unchanged, same E071 truth permutation and fitting alphabet. No new dictionary or feature fits. Abort on unsupported alphabet or insufficient selected tokens without substitutes. Verify token-ID disjointness against E055/E057 and E071 evaluation selections. Source books remain previously exposed related modern translations, not main manuscript holdouts.

Evaluate all16 new starts and the four E071 previously selected keys on this common new interval. Report primary score-selected results, prior-key comparison, correct-key word and bag baselines, oracle coverage and character-weighted key accuracy. New keys are chosen without evaluation text or truth. Do not select the larger budget using evaluation performance; this is one reported intervention, whatever its outcome. Native decipherment/language claims remain prohibited.

## Operations and verification

