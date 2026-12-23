# E1968 - Capacity of one common page-sharing strength

## In plain language

Sharing word preferences across lines recovered some missing
Voynich repeats, especially repeats of spellings absent from
the donor lines. We asked whether turning that same sharing up
or down could fit two measurements at once. One measurement
counts all repeats and the other counts repeats missing from
the donor lines. No single strength fits both full transcriptions,
even when each gets its own strength. Removing one group in
each transcription does make a fit possible. This leaves the
result sensitive to those groups. The next test will allow
different kinds of word to share preferences differently.

## Frozen outcome

**COMMON_SHARING_CAPACITY_FULL_JOINT_EXCLUDED** at the original
±1-per-thousand tolerances. Values at λ = 0 and λ = 1 reproduce
E1967's independent and page-shared reference means. Exact
outward endpoints allow for decimal archival rounding.

| Witness | Total-repeat strengths | Donor-absent strengths | Separation between the intervals |
| --- | ---: | ---: | ---: |
| ZL EVA | [1.88527,2.30149] | [1.12590,1.68036] | .20492 |
| IT EVA | [1.21570,1.70468] | [.37502,1.10056] | .11514 |

The 72 deletions contain 70 exclusions. Omitting f36 leaves
[1.14745,1.42725] in ZL and omitting f11 leaves [1.08831,1.15996]
in IT. These feasible intervals also survive the inward rounding
test within the normalized construction's [0,21] parameter range.
That sensitivity is part of the outcome. It does not identify
an error or the cause of either group's influence.

## Verification and exposure

The frozen aggregate producer and auditor completed in about
0.09 seconds each with byte-identical archives. The locked result
was produced before final checking. The final verification script
also read the archived E1967 aggregates once beyond the two
registered passes. That extra successful read is recorded in the
closure. It contained the same derived counts and summaries.
No corpus, transcription strings, image, protected data or
external source was read. The aggregate study is closed.

The deterministic exclusion applies to the full observed group
aggregates under these fixed marginals and a single scale of
their covariance. It is sensitive to group support and does
not give a future forecast, a general dependence exclusion,
a language identification or a reading.

[Protocol](../experiments/E1968_COMMON_SHARING_CAPACITY_PROTOCOL.md) |
Closure
