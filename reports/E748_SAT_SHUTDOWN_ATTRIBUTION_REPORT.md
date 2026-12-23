_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E748 — Proof logging associated with the local shutdown failure

16 October 2026. Fixed eight-process diagnostic complete; scope closed.
The no-proof adapter qualifies only for independently checked positive answers.

## Plain-language explanation

**Question.** Which tested software setting is associated with the solver crash?

**Approach.** We repeated the same tiny known-answer problems in fresh processes,
switching proof logging on/off and including/omitting the interruption probe.
Each of the four combinations ran twice. No manuscript or natural passage ran.

**Finding.** All four runs with proof logging on wrote correct answers and then
crashed at shutdown. All four with it off wrote correct answers and exited
normally. Including the interrupt probe did not alter that pattern.

**Significance.** We have isolated a reliable working configuration within these
tests: the same pinned solver with proof logging disabled. Its candidate answers
can be checked directly, so a future positive answer need not rely on a proof
log. We still cannot accept an unchecked “no answer exists” result.

**Limitations.** This associates a code path with the failure; it does not prove
the exact low-level cause, establish general software safety or show that a large
text will be solvable. Repeating the same nine cases does not create new language
evidence. The original failed backend gate stays failed.

**Next step.** Register one fresh constructed text outside both earlier source
groups, test the Boolean approach with the known answer hidden, and independently
check any returned key and complete word/rule path. Preserve ambiguity and search
timeouts. Do not reopen the closed E735/E745 passages.

## Fixed design and observed exits

Same python-sat 1.9.dev5 wheel, g4 engine, nine E746 CNFs, 35 full-map checks and
full-key blocking. Exactly one adapter source change: `with_proof=True` becomes
`with_proof=False`; frozen copy/diff receipt verified. Solver settings, limited
call budgets, timer cancellation/join/clear, vocabulary and inputs unchanged.

| Proof logging | Interrupt probe | Replicate 1 exit | Replicate 2 exit |
|---|---|---:|---:|
| Off | Absent | 0 | 0 |
| Off | Present | 0 | 0 |
| On | Absent | 3221226505 | 3221226505 |
| On | Present | 3221226505 | 3221226505 |

All eight processes wrote their complete payload and final print. No timeout or
case substitution occurred. The nonzero exit is 0xc0000409. Parent exit receipts
PASS, P2 probe-only association FAIL; two repetitions agree in every cell.

Across repeated runs, the independent audit checked 452
saved solver answers, 196 SAT models and 96 complete key/path
instances. These repeat nine underlying systems and 12 reference keys; they are
not 72 independent language samples or 96 different keys. The 280 full-map queries
matched frozen E746 exhaustive truth. Saved negative status strings remain
UNSAT_UNVERIFIED; no external proof checker was qualified here.

## Gate, audit and preservation

The independent auditor imported no backend or producer helper. It checked every
model against all original clauses and blocking clauses, every key/path against
the supplied finite graph, source-copy bytes, fixed matrix, repetition identities,
all exit/log receipts and classification. It reused the independently checked
review. The no-proof gate requires future independent SAT model and original
word/rule witness verification. It never licenses a natural impossibility or
uniqueness claim from a bare UNSAT message.

The original E747 runtime failure, package bytes and proof-enabled adapter remain
unchanged. No new download, engine, package version, GPU, Azure, protected/native

[Protocol](../experiments/E748_SAT_SHUTDOWN_ATTRIBUTION_PROTOCOL.md) ·
[Independent audit](../results/E748/v1/independent_audit.json) ·
Restricted backend gate
