# E1415 — Audit stopped at a near-zero group sign

4 November 2026. Cycle 68 block 5. Freeze `3361d777c8`.
Producer complete. AUDIT_FAILED_SIGN_COUNT. No audited mechanism result.

## Plain-language account

The earlier test found that endings from the same folio side and
from elsewhere both helped a common forecast. Here we gave the
common forecast a fallback learned from shorter contexts, with
the same total smoothing and the same donors. This was meant to
test whether the earlier improvement depended on a weak baseline.

The producer completed the calculation. The audit stopped when
the two implementations disagreed on how many ZL groups had a
negative drop in the same-side donor gain. One producer group
total was about −5.6 × 10⁻¹⁷ bits. That is consistent with a
rounding difference at zero. The frozen audit counted signs
exactly and stopped, so agreement over the complete result was
never verified.

## Preserved evidence

The first discrepancy was
`ZL_EVA.summaries.side_drop.negative_groups`, with one in the
audit and two in the producer. The producer's negative group totals
were −3.3841243711406817 bits for f31 and
−5.551115123125783 × 10⁻¹⁷ bits for f67. The latter was derived
from the saved producer score ledger, without reading inputs again.
The audit did not save its group-level output. The exact reason
for the discrepancy is therefore inferred from the producer values.

The producer provisionally reported BACKOFF minus BASE of
+.521417 ZL and +.316890 IT bits per eligible word. It did not meet
the registered joint common-smoothing criterion. These values
remain unaudited and support no mechanism conclusion. The original
producer output, auditor failure and input journals are preserved.
All six registered TRAIN archive passes were consumed and are
closed. No rerun or backfill took place.

## Next decision

Park the exact terminal donor and smoothing scopes. For future
studies, test how zero differences enter sign counts before
freezing the audit. This failure falls short of an intermediate
breakthrough and leaves the audited E1414 result unchanged.
