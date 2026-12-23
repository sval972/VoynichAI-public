# E1283 — Does recency matter beyond the two nearest words?

4 November 2026. Cycle 42 block 3 decision and protocol.

Select a prediction about allocation among older types.
Recent-use copying predicts more probability for types
last used closer to the target. Stable eligibility gives
equal probabilities, while a reverse ranking provides a
comparison with exactly the same concentration as recency.
E1207 compared single donors one and two words back and
closed that scope. E1211 calibrated repeat forecasts at
those distances. E1282 varies prior multiplicity, which
does not determine the order of last appearances. Park a
new rate sweep and leave the former spacing branch closed.

Use exact E1165 EVA TRAIN frames and phase-matched E1193
and E1198 fits, four frame and eight numeric passes. The
hash lookups miss bounded coverage. Reconcile E1182,
E1193, E1198 and E1282. No raw, image, protected or external
inputs. Reuse E1282's projection, verify the admitted line
identities and event hashes against the E1198 archive.
Supply the first word and use only actual same-line history.

For each target identify the distinct previously seen types
whose most recent occurrence is at least three words back.
Thus types that appeared in the two nearest positions are
excluded even if they also occur earlier. Require two or
more eligible types. Rank them by most recent occurrence,
so rank 1 is closest. At a prefix with k ranked types,
RECENT gives rank r weight k+1−r, OLD gives it weight r,
and TYPE gives weight one. Divide each set of weights by its
sum. RECENT and OLD permute the same probability masses.
Mix each copy law at 1/12 with the identical E1282 stopped
word baseline. All three assign exactly the same total
probability to the candidate set and the same probability
to every type outside it. No lookahead, length oracle, or
use of other lines. Score every eligible target.

Before scores require 200 eligible prefixes across 15
groups and 25 targets actually reused from the older set
across eight groups in both witnesses. Otherwise
UNASSESSABLE_RECENCY_SUPPORT. Keep unchanged-probability
cases. Compare equal-group bits per eligible target and
2,000 paired group draws with seeds 1283000/1283001.
A law wins if it beats both others by more than .01 bits
and both lower ranges exceed zero in both witnesses.
Otherwise UNRESOLVED. Report full directions and a
descriptive older-reuse-only contrast. No rate, ranking,
lag or support change follows automatically.

Check no future use, exact reversal/concentration,
normalization, direct event probability, source identity,
off-fold fits, support and both receipts on owned data.
Run both metadata preflights before freeze. Expected
under 60 seconds and 32 MiB per phase, caps 300 seconds
and 32 MiB. Preserve failures and retire unused passes.
Source order and adaptive related TRAIN witnesses limit
the inference. No historical chronology or meaning follows.
