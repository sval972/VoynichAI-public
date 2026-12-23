_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1774 — Historical control for focused-anchor third-word forecasts

## In plain language

We tested the same focused-anchor prediction in the
Voynich training pages and two literal readings of a
same word model, page cap and fitting rules applied to
both corpora. The study required accurate pair-match
rates before comparing third-word failures across them.

The historical readings met the pair check and a single
strong anchor overpredicted third matches in both. The
Voynich pair check failed after removing individual
physical groups. The planned cross-corpus conclusion is
therefore unassessable, even though the focused mechanism
failed in the historical control itself. This gives no
reason to classify the Voynich text by that failure alone.
Next test a different prediction in Voynich: whether pure
exact copying can also explain cross-line one-edit neighbors.

## Evidence and limits

All ten outer pair-strength fits and all four conditional
cohorts meet support. Historical pair strengths range from
.3721 to .4363 and native from .1972 to .3439. The paired
historical loader retains the original 59,158 accepted and
4,068 excluded records. The native width rule retains
3,178 positions before the held familiarity and page caps.

| Reading | Active groups | Equal contexts / matching targets | Held pair gap | Focused third-match gap |
| --- | ---: | ---: | ---: | ---: |
| ZL | 28 | 50,019 / 2,580 | −.004397 | −.079046 |
| IT | 28 | 50,019 / 2,580 | −.004397 | −.079046 |
| Historical facsimile | 122 | 91,691 / 2,739 | −.000848 | −.057003 |
| Historical diplomatic | 122 | 95,342 / 2,973 | −.000604 | −.056131 |

The Voynich pair deletion range is [−.009478,−.001058] in
both identical aligned neutral observations. It exceeds the
.005 calibration margin, so the registered outcome is
UNASSESSABLE_PAIR_CALIBRATION. Both historical pair deletion
ranges lie within tolerance. DIFFUSE beats FOCUSED by
+.04678 [+.03508,+.05781] in the facsimile and
+.04440 [+.03196,+.05633] in the diplomatic reading.
The historical focused rate gaps stay below −.0559 in all
deletions. These are conditional results for one edition
and model. No contrast across all four readings is licensed
by the frozen rule, and no language inference follows.

AUDIT_PASS, maximum arithmetic difference 4.55e−13. Two
E008 TRAIN and two E013 derived historical passes closed.
Producer 12.12 s and auditor 13.47 s, under 292 MB. No
protected, raw, image or outside access.
[Protocol](../experiments/E1774_HISTORICAL_THIRD_WORD_CONTROL_PROTOCOL.md)
and closure.
