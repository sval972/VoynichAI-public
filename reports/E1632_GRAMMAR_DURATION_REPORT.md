_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1632 — The fixed word grammar alone does not reproduce literal i durations

## In plain language

We gave two models the same alphabet, word lengths and letter
transition probabilities. One could use any spelling at a given
length. The other could use only spellings admitted by the
existing Stolfi normal-word grammar. We calculated their run
counts exactly over all possible words of each length.

The grammar accepts more than 95% of eligible recorded words in
both readings. Its restriction raises the predicted rate of runs
that reach two `i` signs, from about 26% to about 31%. In the
recordings the rate is about 72%. The restricted law also gives
too much probability to runs reaching three. It therefore misses
the registered duration comparison by a wide margin. The audit
agreed on all exact expectations.

The result separates the permitted spellings from their relative
frequencies. This particular grammar restriction helps only a
small part of the way under the matched letter law. Other
probability weights are open. Next ask whether the nearby signs
or the rest of the word predict the missing run count.

## Frozen results

`FIXED_GRAMMAR_RUN_CRITERION_NOT_MET`, `AUDIT_PASS`, freeze
`a97745537de4ee5337ce44b5f3263fcaa8325175`. All word lengths
have nonzero grammar mass. Equal-group grammar coverage is
96.638% ZL and 95.554% IT. Of 4,982/12,644 words admitted by
the common alphabet and length scope, 4,801/12,100 meet the
hard grammar. The other 18/32 retained words are outside the
common scope. Grammar-rejected words within that scope remain
in the original counts.

| Sign and view | Native D | Alphabet-only D | Fixed grammar D |
| --- | ---: | ---: | ---: |
| i, ZL | .488599 | .006752 | .024477 |
| i, IT | .489216 | .006289 | .024578 |
| e, ZL | .037905 | .004561 | .012324 |
| e, IT | .031113 | .004732 | .012808 |

For i, fixed grammar S2 is .311762/.311537 versus native
.719682/.723571. Fixed grammar S3 is .072718/.072477 versus
native .029343/.034338. The D and S2 gaps both miss the .05
rule. e is a separate diagnostic. The model estimates are
ratios of exact expected counts at each group's fixed lengths.
The grammar is manuscript-informed prior art. This result is
not a physical grouping decision, language, reading or certified
intermediate breakthrough.

The maximum audit difference is zero. Exact group counts, weights
and all expectation fractions agree. Producer 3.63 s, auditor
3.42 s, under 121 MB. Four exact TRAIN/fixed-rule passes closed.
No Stolfi page or raw rules, protected text, image, outside
