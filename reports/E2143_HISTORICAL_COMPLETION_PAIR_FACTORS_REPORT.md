_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2143. Documented expansion changes the value of sign pairs at spaces

## In plain language

We used a readable medieval edition that records
both the written and the expanded forms of words.
We applied only expansions that kept the same
word lengths and recorded spaces. In each version,
the predictor had the two original word lengths
but had to decide which came first. This gave it
two possible places to put the space.

Knowing which two signs tend to go together helped
more after expansion when the model already knew the
separate signals for word starts and ends. The full
space forecast still got a little worse after expansion.
The simpler forecast using the individual signs got
worse by more. The two-sign cue also got worse when
used by itself. These outcomes can coexist because
each forecast assigns probabilities to both choices.

The result shows that a real writing or edition change
can alter this cue even with unchanged word lengths and
spaces. It cannot tell us what produced the Voynich cue.
Next we will test whether the first sign of a Voynich
word helps predict its ending, with nearby signs,
width and page controlled.

## Frozen comparison

**POSITIVE** for the paired change in FULL over EDGES.
The EDITED roster reproduces E2118's 2,977 eligible
pairs in 123 original page events. Exactly 1,478 edits
leave both facing pairs unchanged and give zero score
change under all laws. The other 1,499 pairs exercise the
new contrast. The 522 stock-matched pairs reproduce
E2118's roster, and the FULL over FAIR value reproduces
its published ONE result in both versions.

| Panel and contrast | Written | Expanded | Expanded − written [paired range] |
| --- | ---: | ---: | --- |
| All edited, FULL over EDGES | .04780 | .10368 | +.05588 [.04231, .07138] POSITIVE |
| Changed facing pairs, FULL over EDGES | −.00328 | .10432 | +.10760 [.08126, .13643] POSITIVE |
| Stock matched, FULL over EDGES | .06296 | .10470 | +.04175 [.01273, .07639] POSITIVE |
| All edited, FULL over FAIR | .82029 | .79554 | −.02475 [−.04212, −.00475] NEGATIVE |
| All edited, EDGES over FAIR | .77250 | .69186 | −.08064 [−.09679, −.06560] NEGATIVE |
| All edited, STOP over FAIR | .46820 | .32516 | −.14304 [−.16334, −.12200] NEGATIVE |
| All edited, ONSET over FAIR | .63704 | .57312 | −.06392 [−.07919, −.05103] NEGATIVE |
| All edited, PAIR over FAIR | .07840 | .04238 | −.03603 [−.06676, −.00387] NEGATIVE |

Values are equal-page-event bits per assignment.
The full primary deletion range is [.05271, .05762].
Every primary and companion support threshold passes.
The odds components are additive before normalization.
Each model is separately normalized on two cuts, so
their bit scores are not additive contributions.

The two actual width choices and the intervention are
supplied. The same historical fit scores both versions.
The result applies to this paired subset of the edition,
with fixed scores and familiar estimation choices.
It is an independent historical comparison for
interpreting an observable, without fresh manuscript
confirmation, language identification or a certified
intermediate breakthrough.

## Verification and source closure

Both exact E013 aligned passes close. Producer 4.495 s,
auditor 5.370 s, with maximum score delta 2.132e−14
and 386,668 encoded bytes. Complete stopped-word products
reproduce the cut-factor odds, and independent output
checks reproduce every effect and deletion. Both full
owned phases and all 84 regressions pass. The original
source-free dispatch mock omitted the payload hash.
The first output-only verifier used E2118's TWO value
instead of ONE in one benchmark cell. Both failures are
preserved and corrected in the verification wrappers.
was changed or rerun. No manuscript, raw, image,
protected or outside source was opened.

[Protocol](../experiments/E2143_HISTORICAL_COMPLETION_PAIR_FACTORS_PROTOCOL.md) |
Closure |
[Original E2118 result](E2118_HISTORICAL_WIDTH_ORDER_CUT_REPORT.md)
