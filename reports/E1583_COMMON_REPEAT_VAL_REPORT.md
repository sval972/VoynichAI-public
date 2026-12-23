# E1583 — Common-position repeat excess transports on reused validation

## Plain-language account

**Question.** Does the earlier repeat excess persist on the previously used
validation groups when a repeat counts only if both transcriptions support
its target and an earlier matching word at corresponding positions?

**Approach.** Use every minimum-edit alignment on each common line, as in
E1582. Keep only repeat targets supported on every such path. Compare that
conservative count with the existing six-model ceiling fitted on TRAIN,
without fitting anything to validation.

**Finding.** On 307 common lines, both transcriptions have 50 guaranteed
shared repeats. The conservative gaps averaged about 13 more repeats per
1,000 targets in each witness. Both lower group bounds clear the registered
margin of two. This is an audited transport of the conditional constraint.

**Limit.** These groups have been used before. The result applies to recorded
spellings under the stated alignment and six fixed models. Shared transcription
errors, other spelling laws and other production processes remain possible.
The TRAIN co-location result still falls short of its stronger group criterion.
No copying cause, language or translation is established.

**Next step.** Treat shared repeat targets as a constraint a proposed
production mechanism should explain. Select a new mechanism using TRAIN
evidence alone. The reused validation results remain outside feature design.

## Frozen results

`TRANSPORTED_COMMON_POSITION_OBSTRUCTION`, `AUDIT_PASS`, freeze `d16800a8b6`.
The common intersection retains all 307 ZL lines and 307 of 702 IT lines, with
17 physical groups and nine multiple-path lines. The complete source ledger
retains the other 395 IT lines as unmatched. Common locations use the original
tail denominator of each witness. No selection by spelling agreement or effect.

| Reading | Ordinary / guaranteed / possible | Original later targets | Lower gap per 1,000, with central 95% range |
| --- | ---: | ---: | ---: |
| ZL EVA | 51 / 50 / 50 | 1,715 | 13.106 [2.355, 26.285] |
| IT EVA | 54 / 50 / 50 | 1,737 | 13.393 [2.759, 26.445] |

Seven groups in each witness have a negative gap. The point and lower bounds
meet the frozen conjunction with equal-group weighting and 2,000 common
fixed-fit draws. This compares the guaranteed subset with an upper bound on
ordinary repeats, a conservative comparison. The original E1550 all-line
transport and E1582 TRAIN cohorts, fit worlds and conclusions are unchanged.
The present two views use the original E1550 full-TRAIN witness-specific
parameters. No intermediate breakthrough is certified.

## Scope and verification

Applied the actual existing standing grant to the two exact E1111 EVA
spelling ledgers, same 17 groups and 34 pages excluding f57. One producer and
one auditor pass per ledger. Both phases additionally read the same unprotected
E1492 TRAIN producer parameter archive once. All six passes consumed and closed.
No prior protected result, raw, STA, other VAL, image, FINAL, provider TEST,
external source or retry. New outputs are `VAL_EXPOSED_NEVER_TRAIN_DESIGN`.

The owned workflow exercised gzip digests, distinct JSON and JSON Lines
routing, scope checks before spelling, join and complete output comparison.
One initially noncanonical invented field order was rejected and retained.
Native calculations agreed exactly on source identities, ordinary and
guaranteed events, all path counts and bootstrap indices. The independently
rounded bounds differed by at most `5.434e-12`. Producer 6.636 s / 61,730,816
bytes peak. Auditor 6.308 s / 62,357,504 bytes peak. Saved complete audit
candidate verified. [Protocol](../experiments/E1583_COMMON_REPEAT_VAL_PROTOCOL.md)
and closure.
