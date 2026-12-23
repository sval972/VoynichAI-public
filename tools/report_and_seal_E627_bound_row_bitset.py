from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
b={}
for n in ['preregistration','output_freeze']:b.update(load('data/metadata/E627_'+n+'.json')['bindings'])
verify_bindings(b)
for t in ['E627_BOUND_ROW_BITSET_QUALIFICATION','E627_INDEPENDENT_BOUND_ROW_BITSET_AUDIT']:check_guard(t)
a=load('results/E627/v1/independent_finite_table_full_key_audit.json');s=load('results/E627/v1/summary.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and s['all_frozen_trajectory_fields_identical']
p=Path('reports/E627_BOUND_ROW_BITSET_QUALIFICATION_REPORT.md');assert not p.exists();p.write_text(f'''# E627: identical search decisions with a compact row check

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
Producer body {s['seconds']:.6f}s; audit {a['seconds']:.6f}s, descriptive only.
Both terminal storage guards are clean. No native evidence, code-bound or
vocabulary change, protected/image exposure, Azure, GPU, publication or contact.

Sources: [protocol](../experiments/E627_BOUND_ROW_BITSET_PROTOCOL.md),
[audit](../results/E627/v1/independent_finite_table_full_key_audit.json),
[literal derivation](../data/metadata/E627_source_derivation.json).
''',encoding='utf8');dump(Path('results/E627/retention_validation.json'),dict(status='pass_identical_trajectory_bound_row_bitsets',all_complete=True,questions=69792,fixtures=19,all_trajectory_fields_identical=True,no_native_tables=True));print(seal('E627',p.as_posix(),'E627all69792source-free cases retain identical answers/witnesses/nodes/states;19fixtures and independent full-key audit pass. Timed blind replay separately registered.',['src/statistics/finite_support_table_bitset_decision.py','tests/test_finite_support_table_bitset_decision.py'],'Exact fully-bound row bitset optimization and identical source-free trajectories',b))
