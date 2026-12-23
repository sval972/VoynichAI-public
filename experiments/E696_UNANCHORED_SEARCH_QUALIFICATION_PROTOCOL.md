_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E696 — Source-free qualification of bounded unanchored literal-key search

E695 shows exact partial-key preference with strong anchors. Qualify a different
bounded heuristic before any new known-source use. Do not retry E695 ALL,
raise its caps, alter its fixed models or use native/protected material.

Model: same alpha1/10 order2 character prior, one common injective single-letter
map from observed opaque units to an explicit alphabet, unused letters retained
as possible assignments. No supplied mappings, dictionary, gaps, teacher or seed
for an encoder enters inference. No unobserved cipher padding. Unknown mapping
state has one value per observed unit; moves swap two occupied values or replace
one value with an unused letter. Thus every injective observed map is reachable.

Compile cipher-trigram counts including BOS/BOS and EOS; log score is the sum
of count×log conditional probability. Only factors involving changed units are
updated. Qualify this sufficient-statistic/delta identity against full direct
scores for every possible move of every key in small finite cases. Every100
steps recompute sum to monitor/reset floating drift. No length or model tuning.

Restart0 uses cipher frequency versus training-letter frequency with Unicode/
unit-label tieorder. Other restarts sample injective maps uniformly from explicit
alphabet. Restart RNG seed=seed+1000003*restart. Each step picks a uniform
observed position and a uniform alphabet value, swapping if occupied. Temperature
geometrically5.0→0.05 across steps. Accept nonnegative delta; otherwise accept
with exp(delta/T) using the same local RNG. Retain initial and each floating
incumbent improvement per restart; choose among retained candidates by exact
rational score. Floating search path is approximate; no global optimum or full
tie/uniqueness claim even after a successful recovery.

unit streams contain all observed units. Fixed random training strings. For all
finite injective maps/all position×letter moves independently verify decoded
text/logscore/delta/state legality/reachability. On each case run3restarts×120
steps and independently replay every proposal/acceptance using full direct log
scores; compare retained states/exact preferences. Borderline floating acceptance
differences fail/retain diagnostic, never silently relax tests. Compare found
best with exhaustive exact optimum, retain misses, make no success prediction.
Record maximum numerical errors, all seeds/cases/traces/best candidates.

Freeze code before qualification; independent implementation does not import
producer factor/move/search logic. Exact probabilities use independent existing
count-table oracle. Qualify input errors, unused letters, no padding, repeated
units, label relabeling, deterministic reproducibility, singleton alphabets and
no cross-query key state. Report plainly, state/seal/localcommit. No real source
window parsing, native/protected data, GPU, Azure, downloads or resets.
STOP Disk154/NTFS140. Actual source transfer requires separate registration.
