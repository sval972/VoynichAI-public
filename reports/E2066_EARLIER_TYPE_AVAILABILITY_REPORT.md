# E2066 — Earlier parent availability stopped at the output-size limit

## In plain language

We tried to ask whether a shorter spelling was already recorded
when a longer relative first appears on the same page. The study
had a fixed rule for possible relatives and kept word count and
complete line contents in its comparison. The program reached
the reporting step and found that its full saved result would
exceed the limit we had set. The invented run had fewer distinct
spelling relationships than the manuscript. It did not expose
the output size problem.

The completed group checkpoints identify which groups were
processed, without retaining the direction estimates. There is
no finding about which spelling came first. The original input
pass is closed and the unused audit pass is retired. Next test a
different question that can be answered with compact counts:
for all first appearances, how many spellings would need a
fresh start even when one basic edit may use any earlier word?

## Original run and disposition

**UNASSESSABLE_OUTPUT_CAP**, freeze `f70e58b46769af6f84692c951aaa937c36464582`. After 88
group checkpoints and before the result writer, the producer
hit the fixed four MiB bound on encoded output. The original
trace points to the output guard. Timing was 21.427 s with
a working-set peak of 119,259,136 bytes. No result archive or
completion receipt was created. The progress log contains
group identities and page counts. It has no estimates to
interpret. No auditor journal or start receipt exists.

The exact strict derived E008 TRAIN producer pass is consumed.
The unused auditor pass is retired. Both are closed for this
study, without data or calculation backfill. The first result
cap failure is preserved. No new protected, image, raw or
external material entered. Any later program must give its
output cardinality a verified bound. The next study will use
the standard substitution, insertion and deletion graph to
count mandatory fresh starts and avoid replaying this assay
of pure one-to-two replacement direction.
[Protocol](../experiments/E2066_EARLIER_TYPE_AVAILABILITY_PROTOCOL.md) |
Failure |
Closure
