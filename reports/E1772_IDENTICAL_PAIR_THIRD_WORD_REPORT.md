# E1772 — Hidden third-word predictions at identical pair probabilities

## In plain language

We gave the copy and independent-anchor models exactly the
same probabilities for every pair of words. We showed each
model two equal spellings on different lines and asked it to
predict a hidden word on a third line. The models differ in
how much seeing an equal pair makes them expect a third copy.

One strong anchor predicted far too many third matches. Many
weaker anchors were the only model to get the overall match
rate within tolerance in both transcriptions. The copy model
assigned somewhat better probabilities to actual held
spellings, but it did not win against every rival in both
views. Correct rates and accurate forecasts are separate
tests. Next test the same laws when the two visible spellings
differ, which changes how each model distributes its extra
probability.

## Evidence and limits

The exact aligned observation has 27 physical groups, 99,171
equal contexts and 5,955 matching targets in both views.
Its equal-group third-match rate is .033845. ZL/IT expected
rates are IID .012073/.013942, COPY .019193/.021925, FOCUSED
.081495/.080924, and DIFFUSE .028967/.031220. DIFFUSE alone
stays within .015 in both full views and every deletion.
COPY passes calibration in IT only.

| Conditional bits per target | ZL | IT |
| --- | ---: | ---: |
| COPY − IID | +.01120 [+.00048,+.02329] | +.00855 [−.00122,+.01958] |
| COPY − DIFFUSE | +.00567 [−.00560,+.01667] | +.00821 [+.00009,+.01739] |
| COPY − FOCUSED | +.05722 [+.01301,+.10706] | +.05865 [+.01788,+.10649] |
| DIFFUSE − FOCUSED | +.05154 [+.01617,+.09076] | +.05043 [+.01699,+.08869] |

No model clears the frozen .005 score margin and positive
paired lower range against every rival in both views.
The focused model's overprediction and inferiority to both
dependent rivals are consistent across views on this equal
context scope. This is a conditional result on shared
familiar words and related TRAIN transcriptions. The roles,
class, familiarity and two context spellings are supplied.
It gives no chronology, identified language or interpretation.

AUDIT_PASS, maximum arithmetic delta 1.82e−12.
Two E008 derived TRAIN passes and two E1761 parameter
receipt passes closed. Each source digest was checked on
its journaled read. Producer 12.04 s and auditor 12.74 s,
each under 119 MB. No protected, raw, image or outside access.

[Protocol](../experiments/E1772_IDENTICAL_PAIR_THIRD_WORD_PROTOCOL.md)
and closure.
