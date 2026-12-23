# First failures alone require hundreds of added tablets

4 November 2026. Cycle 76 block 4. E1453 frozen at `534ea1ab46`.
SUBSTANTIAL_ADDITIONS, CEILING8_INFEASIBLE, AUDIT_PASS.

## Plain-language account

The published shelf sometimes cannot draw the sign needed
to continue a word. In other cases it can draw the sign,
but every matching tablet gives the wrong stop decision.
We took the first such failure for each affected word and
asked for the fewest tablets that could cover those demands
while keeping every original tablet. Repeated failures can
share an addition if the same tablet would cover them.

The exact minimum was 481 new tablets for ZL and 722 for IT,
compared with 600 main tablets in the published stock. This
addresses only the first failures. Once those were covered,
the same words could fail again. A separate check found
that a proposed ceiling of eight on all additions would
leave some first failures impossible in both transcriptions.
The next question is how much a small patch could cover
if it targeted the most common failures first.

## Observations

| Witness | First-zero observations (groups) | Distinct address and sign cells | Sign missing | Only required action missing | Two-tablet cells | Minimum additions |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 3,093 (42) | 436 | 359 | 77 | 45 | 481 |
| IT | 7,477 (44) | 635 | 525 | 110 | 87 | 722 |

The unrestricted minima are about 80% and 120% of the
published 600-tablet main inventory. A tablet adds support
only for its own address and sign. A required stop at age
\(k\) needs a threshold at most \(k\), and a continuation
needs one greater than \(k\). At most two tablets suffice
in a cell for these finite requirements. A second is
necessary when no single threshold can serve both actions.
The independent audit reproduced the minima using interval
covering and compared both methods with exhaustive owned
cases.

At a ceiling of eight on newly added thresholds, 2 ZL and
6 IT observations require a continuation at age eight. They
span 2 and 3 cells respectively. Their threshold interval is
empty. On the feasible remainder, the minima are 480 and
719 additions. This is a hypothetical ceiling for additions,
with no claim that eight is a general historical limit.

The audit reproduced all E1452 denominators. The 44 / 108
unrepresented starting addresses and 1,780 / 4,181 complete
paths remain separate from repair demands. All per-cell
certificates are retained. Two numeric TRAIN passes closed
without opening the corpus frames or original stock.

## Inference and next decision

A small additive patch cannot cover every saved first
failure. The minima are exact for those failures and are
lower bounds for complete path support. They do not identify
a viable revised inventory, the effect on probability
weights, or what the historical writer did. The transcriptions
share one manuscript and the evidence falls short of an
intermediate breakthrough.

Next screen a frequency-sensitive budget bound using the
same saved demands. Give the proposed patch at most 60
new tablets and count the most first-zero occurrences it
could cover, allowing the best thresholds and addresses.
Compare that maximum with a fixed target such as 90%
coverage. This distinguishes a large collection of rare
requirements from a deficit that remains material even
when additions favor the most common contradictions.
