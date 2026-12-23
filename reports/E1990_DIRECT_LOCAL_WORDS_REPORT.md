# E1990 — Word forecasts with exactly matched width probabilities

## In plain language

Could the remaining excess of matches between different line positions be
a side effect of how we estimate each spelling? Both forecasts used the
same words from other lines on the page. They assigned exactly the same
probability to every word length. The difference was how they divided that
probability among spellings. The previous method, which estimated width
and spelling in separate steps, assigned better probabilities to observed
words overall. The direct method improved guesses for spellings already
seen on the donor lines, but lost more on spellings absent there. Both
methods still predicted too few exact and near matches. The next test
will ask whether several shared spelling patterns, each allowing edits,
can explain the recurrence without predicting too many three-line repeats.

## Frozen result

**FACTORED_SCORES.** Direct minus factored log score (bits per familiar
target, averaging groups):

| Witness | Changed-law slots / groups | All | Donor visible | Donor absent |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | 3,710 / 30 | −.20398 [−.28737, −.11674] | +.75054 | −.55263 |
| IT EVA | 11,083 / 42 | −.36327 [−.43034, −.29597] | +.58513 | −.85474 |

Both differences exceed the frozen .02-bit threshold and survive every
group deletion. The visible and absent subsets are diagnostics using
held spellings to label outcomes. They cannot be used to choose a
forecast for a hidden word.

Observed minus independent cross-role matches per thousand, with three
distinct event types:

| Witness | Law | Exact | Substitution | Insertion/deletion |
| --- | --- | ---: | ---: | ---: |
| ZL EVA | Factored | +10.929 | +6.765 | +8.101 |
| ZL EVA | Direct | +10.456 | +6.284 | +7.481 |
| IT EVA | Factored | +5.894 | +7.151 | +9.308 |
| IT EVA | Direct | +5.175 | +6.714 | +8.649 |

All cells are robust positive under the registered rank and deletion
rule. Neither law meets joint independent-rate equivalence. Against the
broader symmetry ceiling of twice the independent exact rate, factored
exceeds the registered rule in both witnesses. Direct passes that rule in
ZL only. Its IT excess is +1.806 with range [−.363, +4.280] and deletion
range [+1.161, +2.036]. The evidence against symmetry is conditional on
the word law. The weaker score from direct smoothing does not make that
caveat go away.

## Verification and scope

The 183 page rows, 252 held parities, 3,732/11,104 familiar targets and
30,633/220,169 cross-role opportunities resumed the E1972/E1986 geometry.
Only role and familiar status were supplied on held lines. The word
lengths and spellings were scored outcomes. Strict E008 TRAIN remained
separate by witness. Two registered passes closed, taking 144.44 and
151.60 seconds. Both archives have SHA256
`8b9b921b8e77794d04786e95a2e90d66bff59e3d05951fe21b4c4b808536d12c`.
Post-run verification used the new outputs and receipts only. No
protected new access and no outstanding E1990 work.

This is a comparison of conditional probability estimates on previously
used TRAIN material. It neither assigns meanings to spellings nor
identifies a physical writing process. There is no intermediate
breakthrough claim.

[Protocol](../experiments/E1990_DIRECT_LOCAL_WORDS_PROTOCOL.md) |
Closure
