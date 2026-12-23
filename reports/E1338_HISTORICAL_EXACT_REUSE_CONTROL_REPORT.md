_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1338 — Exact same-length word reuse also improves known-writing forecasts

4 November 2026. Cycle 53 block 3. Freeze `03234ea735`.
Outcome `REUSE_GAIN_PRESENT_IN_KNOWN_WRITING`. Independent `AUDIT_PASS`.

## Plain-language account

A small chance of reusing an earlier same-length word improved
Voynich spelling predictions. We tested the same rule on two
spelling model, fitted separately in each reading, and a fixed
1/128 chance of drawing from the earlier same-length word pool.

The reuse rule improved prediction in all four readings. We compared
cases with the same word length and similar donor opportunities and
baseline probability for those donors. The gain in known writing
means that a positive exact-reuse score can occur in ordinary text.
It cannot, by itself, discriminate a special Voynich production
mechanism. The result does not rank the four gains or generalize from
one historical work to all writing.

Next screen a different comparison. Ask whether a common local
spelling model also underpredicts adjacent exact repeats in the known
text, with length and the predicted probability of the previous word
controlled. A reuse score and a repeat-count calibration measure
different things. No historical operation, reading or intermediate
breakthrough is established.

## Frozen results

Bits per eligible target, standardized over 20 common cells.

| Reading | Matched targets | Groups or pages | Mean and central 95% range |
| --- | ---: | ---: | ---: |
| Voynich ZL | 1,072 | 43 | .175796 [.093160, .289335] |
| Voynich IT | 1,112 | 43 | .173211 [.099084, .271954] |
| Wormianus FAC | 12,786 | 123 | .568111 [.148267, 1.192791] |
| Wormianus DIPL | 14,612 | 123 | .230912 [.166676, .301336] |

All four means exceed .005 with positive lower bounds. There were
1,100/1,130/4,692/2,901 eligible but unmatched targets in the same
reading order. The historical intake preserved all 59,158 accepted
alignments and 4,068 exclusions across 11,347 conservative runs and
123 pages. FAC and DIPL are separate readings of the same edition.
Runs can start after an excluded passage, and the model resets at
the recorded run boundaries. The comparison uses a common first-order
spelling architecture, so its gains have a different baseline and
denominator from E1336.

## Verification and closure

The audit reconstructed the aligned readings and runs, checked the
held-out count fits and Unicode escape probabilities, and reproduced
common support, all aggregate scores and paired resampling calculations.
Sixty-six source-free checks passed. Producer and audit took 8.81
and 8.51 seconds. The compressed aggregate packets total 1,677,654 bytes.

All eight exact derived passes are closed, four TRAIN and four historical
archive passes. No new edition or source retrieval, raw or protected
49% used and 51% remaining. The secondary window was unavailable.
