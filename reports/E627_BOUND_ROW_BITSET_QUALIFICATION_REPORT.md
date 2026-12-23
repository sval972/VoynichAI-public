# E627: identical search decisions with a compact row check

## Plain-language explanation

**Question.** Can we avoid scanning thousands of candidate rows at every search
step while preserving exactly the same decisions?

**Approach.** A row is ready when all its units have assigned codes. We mark
every row still requiring an unassigned unit and take the remaining compatible
rows in one bitset calculation. We select the same first row as before.

**Finding.** All69,792 source-free cases return exactly the previous answers,
positive witnesses, negative certificates, node counts and state counts.
Independent full-key and completion-cylinder checks pass, as do19 fixtures.

**Limits.** No native or control search is rerun here. Identical decisions on
these examples do not yet establish a real-case speedup or a decipherment.
Timed searches may later reach different amounts of the same search tree.

**Next.** Register a same-input replay on blind controls, then native cases,
retaining every earlier positive and censor as separate evidence.

## Evidence and scope

The new module preserves the original solver source. A literal derivation
receipt records the sole semantic edit: fully bound rows equal compatible
rows minus the union of incidence masks for all unassigned units. Validation,
ordering, branch choice, capacity, memoization and resource bounds remain.

The69,792 cases comprise57,792 exhaustive two-unit questions,10,000 random
three-unit questions and2,000 large original-alphabet cases. Outcomes remain
54,805 POSSIBLE/14,987 IMPOSSIBLE/0 UNKNOWN. The independent auditor enumerates
complete small-key families and checks large planted/contradictory certificates;
it imports neither engine. Its unchanged oracle logic is explicitly derived
from the preserved E618 auditor with path and fixture-count substitutions.

Five new fixtures include6,144 exhaustive small incidence-mask comparisons,
100 five-thousand-row/37-unit masks, literal noncontiguous units, a resource
censor and original58,806-code capacity. Fourteen existing fixtures also pass.
Producer body 20.009352s; audit 6.476448s, descriptive only.
Both terminal storage guards are clean. No native evidence, code-bound or
vocabulary change, protected/image exposure, Azure, GPU, publication or contact.

Sources: [protocol](../experiments/E627_BOUND_ROW_BITSET_PROTOCOL.md),
audit,
literal derivation.
