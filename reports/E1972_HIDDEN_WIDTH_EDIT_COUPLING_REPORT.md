# E1972 - Unknown-width exact, substitution and length-changing repeats

## In plain language

We kept the complete-word probabilities from the previous test,
which did not know the target lengths. We then gave the models
three ways to make close pairs of words on different lines.
One favors exact copying, one permits a single sign substitution,
and one permits adding or removing one sign. Their individual
word probabilities and exact-repeat increases were matched.
None could reproduce the observed exact repeats and both kinds
of close variant at the same time. This held in both transcriptions
and when any one manuscript group was removed. We will next use
known paired writing to check whether marked abbreviation changes
the balance between these two kinds of close variant.

## Frozen evidence

**HIDDEN_WIDTH_EDIT_COUPLING_ALL_EXCLUDED**. The copy and
two edited pair laws have identical exact-repeat moments at
each original held parity. All shared weights in the full
mixed-edit triangle and copy interval fail ±1 on at least
one of the three rates. Both separate witnesses and the common
parameter region have empty conservative outward sets. All
72 deletions preserve these failures.

| Witness | Observed exact / substitution / indel counts | Independent shortfalls per thousand pairs | Active same-role pairs / groups |
| --- | ---: | ---: | ---: |
| ZL EVA | 1,393 / 1,868 / 2,472 | 10.408 / 7.088 / 8.212 | 68,382 / 30 |
| IT EVA | 7,690 / 11,785 / 15,440 | 6.319 / 5.616 / 7.622 | 510,035 / 42 |

Shortfalls are equal-group rates. Counts are pooled across
the held parities with the original 99,015/730,204 total
distinct-line familiar opportunities. Both graph families
have substantial stock support in all other-fold fits.
The independence reference exact shortfall reconciles with
E1971 at stored precision.

A separate algebraic explanation applies to both full panels.
Under the registered common edge mass, the increase in all
one-edit pairs can be at most the increase in exact pairs.
At the independence baseline the joint one-edit shortfall
exceeds the exact one by 4.892 in ZL and 6.919 in IT. Even
allowing one unit to each of the three residuals cannot bridge
these full-panel gaps. The exact polygon test also covers the
deletions, where this simpler inequality can be weaker.

## Verification and limits

Freeze 72f8cf0deb. The audited graph routines use grouped masks
and replacement enumeration independently for substitutions, and
two inverse routes for insertions and deletions. Both complete
archives agree. Producer 326.1 s, auditor 331.8 s, each at about
99 MiB peak. The exact source and output hashes are recorded. Two E008 strict
TRAIN passes close. No raw material, protected inputs, grammar,
historical source, old archive or images entered.

The graph endpoints deliberately match their outgoing one-edit
mass and cap it at half the independent nonrepeat amount.
The result excludes that specified family and its rates.
More concentrated neighboring mass, a different marginal,
sharing between different indexed roles and placement across
whole pages remain open. Recorded edits are changes in the
typed witness strings. This is no inference about actual
copying direction, writing system, language or meaning.

[Protocol](../experiments/E1972_HIDDEN_WIDTH_EDIT_COUPLING_PROTOCOL.md) |
Closure
