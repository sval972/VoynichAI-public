_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Can a commission history identify simultaneous work?

23 December 2026. **The clearest distinction is between phases under different patrons.** A second name on a contract cannot tell us how many people were working at the same moment. See the historical evidence and source register and [selection ledger](PLAN.md).

|Root and unit|Roles, payment and order supported|Strongest rival or disconfirming evidence|
|---|---|---|
|B1 · Rental system|Stationer recirculates master parts as they return. Multiple simultaneous users possible.|Different user copies or one serial user. Need linked issue, return and execution dates to show parallel work on one copy.|
|B2 · Nuremberg editions|Sponsors, artist shop and printer under coordinated obligations. Reported Latin print end June 1493, imprint July. German finished by December.|Payment and deadlines cannot force overlapping execution. Treating both Latin dates as the identical exact endpoint would conflict. Need dated work logs for both shops.|
|C1 · Ferrara Bible|Two contracted principals from 1455, terms revised during a project dated through 1461. Separate copying fee and named binder. Best outside reference for assigned roles.|Shared project allows serial or overlapping tasks. Payroll omissions and delegation defeat an exhaustive attribution. Need dated acceptances keyed to the same deliverables, plus independent operator and supply records.|
|D1/E1 · Chantilly Hours|Earlier work recorded by 1416, proposed middle phase around 1440–45, Colombe payment order in 1485. Later custodial intervention separately recorded.|If the 1485 hours were another set, documentary linkage fails. A first phase followed directly by the last competes with the more finely divided reconstruction. Need linked item descriptions, deliveries and recipient acknowledgments.|
|D2 · Unfinished work|Visible incompletion motivates a proposed plan.|Independent reservation and subsequent non-delivery not verified. A dated order matched to the same surviving work is needed.|
|E2 · Hengwrt|Earlier cover removal before 1956 rebinding. Distinct possible arrangements.|No demonstrated date of reordering. Earlier reconstructed arrangement may be wrong. Need inventories bracketing treatment.|
|E3 · Harlay|Retrospective shelfmark mapping documented.|Evidence for a change of identifier only. A loss claim needs physical reconciliation beyond a numerical difference.|

A contemporaneous payment identifies the payee at most and can precede work, follow it or cover someone else. No dated pair of unavoidable overlapping manual tasks verified. Distinct commissions by 1416 and in 1485 are ordered **conditional on work identity**, without a measured working interval between them. Approximate middle dates are compatible without supplying two events. No evidence of a complete sampling frame for rates of concurrency, sequence, assistants, correction or later completion.

**Check.** Run `python -I -B -S tools/production_roles_checks.py`. For invented inclusive day ranges, A must finish before B if A's latest finish precedes B's earliest start. Forced overlap requires each earliest feasible finish at or beyond the other's latest feasible start, after enforcing start ≤ finish within each activity. Otherwise, if both schedules are feasible and no order forced, overlap is possible under independent ranges. This means shared calendar days, not necessarily simultaneous effort. Exhaustive schedule enumeration agrees for 10,000 interval pairs including inconsistent ranges. With two distinct principals and two other roles, two to four people can suffice. Nothing fixes unrecorded assistants.

