# E1313 — A shared sign-replacement table gives no reliable gain

4 November 2026. Cycle 48 block 3. Freeze `ab283add3e`.
Outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

For a pair of words that differ at just one sign, we supplied
the earlier word and the position that changed. We asked which
sign would appear there. The local spelling model predicted
from the surrounding signs and word position. Two added rules
learned replacement preferences on other leaves. One learned
separate preferences for each direction, and the other treated
a sign pair the same in both directions. The added rules also
excluded examples with the same unchanged sequence of signs.

Both rules scored a little worse than local spelling alone
when each leaf group counted equally. The differences were
uncertain in both transcriptions, despite adequate support.
The directional rule also had no clear advantage over the
symmetric rule. This leaves the proposed shared preferences
unresolved and gives no intermediate breakthrough.

The next test can ask whether an earlier replacement involving
the same unchanged spelling predicts the new sign better than
an equally available replacement from a different spelling.
That would test a local word-family effect more directly.
Check that matched earlier examples exist before scoring.

## Frozen evidence

| EVA view | Pairs | Groups | Pairs with 20 calibration examples | Groups with those pairs |
| --- | ---: | ---: | ---: | ---: |
| ZL | 851 | 27 | 745 | 25 |
| IT | 6,568 | 40 | 6,527 | 40 |

| Contrast, bits per pair | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| DIRECTION minus BASE | −.04459 [−.12572, +.01958] | −.00266 [−.02837, +.01952] |
| SYMMETRIC minus BASE | −.05398 [−.12743, +.00260] | −.00843 [−.04035, +.01987] |
| DIRECTION minus SYMMETRIC | +.00939 [−.01989, +.03838] | +.00577 [−.01106, +.02448] |

Pooled DIRECTION minus BASE was −.01097 in ZL and +.00174
in IT. Pooled SYMMETRIC minus BASE was −.01855 and +.00283.
Both support and workload gates passed. No law cleared the
joint margin and interval conditions. The tested correction
uses fixed smoothing. The archived baseline can already
reflect familiar spellings and local sign interactions.
The result concerns one changed position supplied to the
model and earlier donor pairs from reused TRAIN.

Fifteen checks and both metadata preflights passed after an
incorrect test module name was corrected before registration.
The initial invocation was retained. The audit used full
word factors in reverse order and reproduced the affected
factor calculation. Producer 6.93 seconds, audit 9.26 seconds.
Four derived TRAIN frame and eight numeric archive passes
closed. See [the protocol](../experiments/E1313_TRANSFERRED_REPLACEMENT_PROTOCOL.md)
and the exposure and closure record.
