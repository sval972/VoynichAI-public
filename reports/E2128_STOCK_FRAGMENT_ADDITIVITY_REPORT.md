# E2128 — Rare word combinations break minimum-fragment additivity

## In plain language

The earlier minimum-fragment rule preserved all
recorded cuts in the tested unspaced Voynich tails.
It also worked after every matched single swap.
We asked whether any order of the observed words
must have that property automatically. The program
checks how an already-started fragment can carry
over from the end of one word to the start of the
next. It can either prove the rule works for every
sequence from a fixed stock or give a concrete
word combination that breaks it.

Eight of ten held stocks have counterexamples.
Across their complete pair census, 124 of roughly
four million possible pairs can break the rule.
None of the 10,971 recorded interior joins does.
Two held stocks have a proof for any sequence
length or repetitions. The stock almost always
makes the rule hold for pairs, but the property
is not universal.

Because the problematic choices are rare in the
type sets, the absence in recorded order alone
does not establish active avoidance or a writing
process. The calculation gives word types equal
status and is not a forecast of natural frequencies.
It leaves the minimum-cover condition as a
constraint on the tested transcription, with no
established reading. The next package will test
a distinct mechanistic question instead of
adjusting this cover criterion.

## Exact results

**HELD_STOCK_COUNTEREXAMPLE.** Each stock uses the
same off-fold INTERIOR fragment palette for its view
and original fold. Fitting and held word stocks stay
separate. All 18 counterexamples across the twenty
stock certificates are two-word walks with an exact
one-fragment deficit, rechecked on the full resulting
typed tape. The two universal certificates occur in
ZL held folds 3 and 4. Their usable graph consists of
the empty state with its ordinary zero-gain transition.

| Scope | Universally additive stocks | Deficient type pairs / possible | Pairs with a crossing fragment | Deficient / recorded joins |
| --- | ---: | ---: | ---: | ---: |
| ZL_EVA FITTING_INTERIOR | 0/5 | 75 / 5,492,040 | 117 | — |
| ZL_EVA HELD_INTERIOR | 2/5 | 10 / 782,712 | 14 | 0 / 2,979 |
| IT_EVA FITTING_INTERIOR | 0/5 | 1,134 / 22,225,054 | 1,260 | — |
| IT_EVA HELD_INTERIOR | 0/5 | 114 / 3,261,524 | 126 | 0 / 7,992 |

Counts are sums over the five separately fitted
stocks in each view. Reappearing word types can
contribute in multiple fits. Nothing in this exact
census turns counts into an independent probability
model of ordinary line placement. Distinct notation
choices, additional roles and unfamiliar word types
remain outside the certificates. The two transcriptions
are related. No language evidence or certified
intermediate breakthrough.

## Verification and closure

Independent state-edge construction, bit-set pair
unions, complete witness scoring and all integer
certificate inequalities pass. Checked exact fold
identity, current-only output hashes, all complete
path edges and corresponding gains. Both full
invented routes and 84 regressions pass. The first
invented fixture incorrectly expected a particular
pair to be compatible. Preserve it with a corrected
longer-only control. Native producer and auditor
outputs are identical. Producer 3.085 s, auditor
3.627 s, 58,559 encoded bytes. Both strict E008
passes close with no native repair or protected
or outside inputs.

[Protocol](../experiments/E2128_STOCK_FRAGMENT_ADDITIVITY_PROTOCOL.md) |
Closure |
[Cycle review](RESEARCH_REVIEW_20261117_FINITE_FRAGMENT_ADDITIVITY_CYCLE.md)
