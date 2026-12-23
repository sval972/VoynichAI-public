# E1581 — Historical repeat comparison stops at input decoding

## Plain-language account

**Question.** Does a documented abbreviation create or erase exact written
repeats inside a run, and does the placement of optional forms matter?

**Approach.** The frozen comparison paired written and expanded spellings in
one historical edition. It planned to count repeats gained and lost, then
compare the original placements with reassignments at fixed expanded word,
page and run role. The exact calculations and the archive parser passed on
invented inputs. The full-size invented analysis also passed its cost check.

**Finding.** The first archive was opened and verified by its digest. A reused
loader then tried to decode its contents as one JSON document. The archive
contains one record per line, and the decoder rejected the second record as
extra data. The paired parser was never reached and no repeat counts were made.

**Limit.** This is a technical failure and supplies no evidence about
historical abbreviation or Voynich. The owned check bypassed the frozen
archive loader. It should have exercised the actual input framing with an
invented multi-record file before any source access.

**Next step.** Keep this scope closed. A separate manuscript comparison can
test how many observed repeats are supported at the same aligned positions
in both transcriptions without choosing one alignment by hand.

## Provenance and exact closure

`UNASSESSABLE_TECHNICAL_INPUT_FRAMING`, freeze `eec9bd4b9f`. Producer opened
only the E013 aligned-record archive at its frozen identity. The first
`JSONDecodeError` was `Extra data: line 2 column 1 (char 915)`. The run archive
and both auditor passes were retired unused. The producer has no complete
output and no progress rows. Verification-only recovery requires complete
saved outputs and is ineligible. No retry, raw source, pixels, native or
protected data access. Earlier E013 and later calibration results remain
closed and unchanged. The owned fixtures and first native failure are
preserved separately. No intermediate breakthrough.
[Protocol](../experiments/E1581_HISTORICAL_REPEAT_PROTOCOL.md) and
closure.
