# E1042 — Owned negative-control correction before source execution

**Question.** Does corrupting a certificate parameter necessarily make its edge
invalid? **Approach.** The first qualifier changed the first edge's start parameter.
**Finding.** That edge was degenerate: every parameter named the same point, so
the altered certificate was still valid. The expected refusal was a fixture error.
The original qualifier, failure log/guard and empty qualification/v1 root remain;
its missing qualification.json is never backfilled. No source geometry ran.

**Correction.** A separately versioned qualifier selects a moving edge and changes
its start parameter to a distinct endpoint parameter. The ownership check must
reject it while the direct geometric check, which ignores certificates, accepts
the unchanged geometry. **Limitations.** This is an authored code control, not
source evidence. Scientific selectors/construction/verifiers and registered
protocol remain unchanged. **Next step.** Pass the full corrected suite before
freezing and executing any source experiment; keep the failed version intact.
