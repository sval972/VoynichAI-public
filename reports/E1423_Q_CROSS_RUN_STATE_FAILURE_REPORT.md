# E1423 — Cross-run q-count audit stopped at a serialization mismatch

4 November 2026. Cycle 70 block 3. Freeze `51fb8a034e`.
Producer SIDE_GAIN. AUDIT_FAILED_CONTAINER. No complete audit.

## Plain-language account

We tested whether separate runs on one folio side share a tendency
in how many words start with `q`. Both forecasts gave every run
the same probabilities when considered alone. They differed only
in whether they let a state carry between runs on the same side.

The producer reported a gain from sharing the state in both
transcriptions. The audit stopped while comparing the two
implementations. One held a probability pair as a tuple, while
the saved JSON returned it as a list. The comparison treated
those containers as unequal before testing their numbers. The
producer result remains provisional.

## Preserved evidence

The first discrepancy was the first ZL side's first run pair.
The audit computed `(0.6506402517589027, 1.3493597482410973)`;
the saved producer pair decoded as
`[0.6506402517589028, 1.3493597482410973]`. The numeric difference
is below the ordinary tolerance, but the frozen audit never
completed its record-by-record comparison.

| Witness | Informative sides / groups | Additional runs | Producer side minus independent runs |
|---|---:|---:|---:|
| ZL | 56 / 32 | 354 | +.020492 [.005781, .035925] |
| IT | 64 / 37 | 260 | +.064824 [.013398, .130148] |

The provisional estimates are equal-group bits per additional
run, with paired resampling ranges. All support gates passed
in the producer. All 2,257 line identities and 1,439 verified
links were retained. The two registered derived TRAIN passes
were consumed and closed. Original output and the failed audit
are preserved.

## Next decision

The saved producer output contains the original numeric line
factors and run partition. A separately frozen, read-only arithmetic
check can reconstruct the side scores from that output alone.
That can qualify the arithmetic without reopening E1422 or
replacing this failed audit. Until then the result falls short
of an intermediate breakthrough and supplies no mechanism
conclusion.
