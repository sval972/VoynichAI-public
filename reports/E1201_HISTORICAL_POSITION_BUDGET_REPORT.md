_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1201 — The historical positional deficit survives matching event counts

## Plain language

test. We checked whether that difference explained why the models ranked in
opposite orders. We reduced the historical fitting counts at each position to
the Voynich IT counts, while keeping the historical pages used for evaluation,
the symbol mapping and the prediction rules fixed.

The reduced historical sample narrowed the gap. The position-aware model with
separate glyph effects still lost to the pooled pair model in both readings
and in all three fixed draws. This leaves a difference after matching event
counts. It does not show that the two texts use different mechanisms. The
distribution of contexts, repeated spellings, genre and representation can
still affect the comparison. Next, test the Voynich position gain on spellings
deliberately withheld from all fitting data.

## Results and audit

Freeze `20d856cb6b`. All original E1200 counts and page scores were reproduced.
The reduced fits used between 18,908 and 25,934 interior observations per
fold, with each of six position strata matched exactly to IT. The same 123
historical page events, 59,158 aligned words and coding decisions remained.
Wormianus edition 0.9.9, Menota, CC BY-SA 4.0.

| Reading | Original AGE_SEP − POOLED_FULL | Matched-budget gain | Paired page range | Three fixed means |
| --- | ---: | ---: | ---: | --- |
| FAC abbreviated | −.038650 | −.024219 | [−.028366, −.020107] | −.023717, −.024469, −.024469 |
| DIPL expanded | −.028299 | −.015917 | [−.019726, −.012237] | −.016136, −.016459, −.015158 |

Bits per all typed codepoints, equal page weights. The paired FAC − DIPL
change is −.008301 [−.011125, −.005302]. At matched positions AGE_FULL still
beats AGE_SEP by .109015 FAC and .121995 DIPL. The exact held-out events and
original fit-derived alphabets are the same in all draws. Matching aggregate
position counts does not match the distribution among glyph-pair addresses.
The resampling interval averages the three fixed draws and varies the sampled
pages. It does not quantify uncertainty from new fits or editions.

`DEFICIT_PERSISTS` with independent audit pass. Seven source-free checks
passed. The audit assigned the sampled indices to cells independently and
verified all exact budgets, selection hashes, scores and paired draws.
Producer 25.120 s and auditor 27.596 s. Two historical archive and six numeric
passes closed. No manuscript or protected text was opened. See
[the protocol](../experiments/E1201_HISTORICAL_POSITION_BUDGET_PROTOCOL.md),
results and
exposure closure.
