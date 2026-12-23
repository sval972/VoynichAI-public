# E1777 — Held forecasts from mixed exact and edit links

## In plain language

The previous test constructed links after seeing the recurrence
rates. Here we learned the strengths from other physical
groups, then predicted actual words on held groups. The mixture
had higher average spelling scores than independent words or
either kind of link alone. The group ranges leave the ranking
unresolved. The mixture matched the three-way repeat rate, but
the two-way exact and one-edit rates did not jointly calibrate.
Next ask whether any shared set of strengths could match both
transcriptions even if allowed to use the target rates.

## Evidence and limits

Both views have the same aligned 68,600 pairs, 1,696 exact
matches and 4,813 one-edit matches across 41 physical groups.
They also share 1,495,145 eligible triples and 1,985 matches.
All five outer weight fits pass support.

| Conditional bits per target | ZL | IT |
| --- | ---: | ---: |
| MIX − IID | +.03008 [−.01279,+.08150] | +.06002 [−.01429,+.17722] |
| MIX − EXACT | +.00634 [−.03048,+.05768] | +.04306 [−.02815,+.16207] |
| MIX − EDIT | +.02977 [+.00405,+.05770] | +.02125 [−.00171,+.04636] |

No winner meets the .005-bit margin with positive paired
ranges against all rivals in both views. Observed minus
expected MIX gaps are −.001270/−.001555 for exact, +.004063/
−.007423 for one edit, and +.0000956/−.0000490 for triples.
Triple calibration passes in both views, while the exact
and one-edit checks fail their full or deletion tolerances.
The exact/edit weights range .06214–.12539/.17865–.26110.
A common pair of weights is used for both views in each fold.

The forecast conditions on known words in supplied layout,
roles, classes and familiarity. The same aligned observations
and separate spelling marginals underlie the related views.
The point gains give no historical edit direction, actual
copy-link identities, language or meaning.

AUDIT_PASS, maximum arithmetic delta 2.78e−17. Two exact
derived TRAIN passes closed. Producer 49.44 s and auditor
52.78 s, each under 126 MB. The original invented graph
error is preserved. Its fixture-only correction passed before
native execution. No protected, raw, image or outside access.
[Protocol](../experiments/E1777_HELD_EXACT_EDIT_LINK_FORECAST_PROTOCOL.md)
and closure.
