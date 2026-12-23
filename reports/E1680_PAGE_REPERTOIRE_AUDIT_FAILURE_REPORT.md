# E1680 — The page-versus-line repertoire comparison failed its original audit

## In plain language

We compared a model that keeps separate spelling preferences for
each line with one that shares those preferences across a page.
The models start with the same probability for each individual
word and use the same recorded word shapes and familiarity states.

Both phases finished, but the independent audit rejected two
counts of groups with negative differences. The two versions
rounded scores very close to zero in opposite directions.
Because the frozen audit required exact agreement on those
counts, the study remains an audit failure. Both complete files
and the original error are preserved. The next study will ask a
separate question about sharing between pages in the same group,
using earlier verified evidence.

## Frozen closure

FAILED_ORIGINAL_AUDIT, freeze
77aa70fdbdc2a02cdc17508513dfb3ca6156f513. Both exact derived
TRAIN passes are consumed and closed. The complete producer
and unverified auditor candidate remain. No retry or audit
override. The support accounting gives 992 ZL cross-line
opportunities in 30 groups and 3,376 in 40 IT groups.

A postmortem of the two saved artifacts finds exactly two
discrete disagreements, both ZL ALL negative-group counts.
IID minus LINE differs 23 versus 22 and IID minus PAGE 29
versus 28. The largest floating discrepancy is 2.842e−14.
Both counts use a strict sign at numerical zero. The audit
tolerance for floats cannot cover a change in an integer sign
count. The closure receipt records the affected group values.
This diagnosis does not alter the original result or qualify
it as evidence for subsequent TRAIN design.

Producer 8.25 s, auditor 8.70 s, under 216 MB. No raw,
protected, images, outside access, scope expansion or retries.
