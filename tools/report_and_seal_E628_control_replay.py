from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
b={}
for n in ['preregistration','input_freeze','output_freeze','audit_method_freeze']:b.update(load('data/metadata/E628_'+n+'.json')['bindings'])
verify_bindings(b)
for t in ['E628_CONTROL_TABLE_ONLY_PREPARATION','E628_BLIND_CONTROL_BITSET_REPLAY','E628_INDEPENDENT_CONTROL_REPLAY_AUDIT']:check_guard(t)
a=load('results/E628/v1/independent_control_replay_audit.json');s=load('results/E628/v1/summary.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5'])
p=Path('reports/E628_BLIND_CONTROL_BITSET_REPLAY_REPORT.md');assert not p.exists();p.write_text(f'''# E628: same control answers with optimized row detection

## Plain-language explanation

**Question.** Does the qualified row-mask optimization solve the four controls
that the previous search could not finish?

**Approach.** Replay all16controls on exactly the same complete tables and
15-second/node/state limits. Search inputs omit old answers and teacher keys.
The only algorithm change is the already qualified fully-bound-row check.

**Finding.** Results remain12possible/4unresolved. All twelve completed positive
witnesses are identical to the previous run. Ten full formal-unambiguous
extensions are retained. No additional control is solved.

**Limits.** The replay body is shorter in this run, but concurrent CPU work
was uncontrolled; this is not a calibrated speedup measurement. Four known
answers still exceed the search budget. No manuscript or language result follows.

**Next.** Test the same qualified implementation on the exact native tables,
then move to additional unchanged-ranked TRAIN constraints. Preserve the four
unresolved controls as a continuing algorithmic limitation.

## Audit and preservation

All16table-only inputs are reconstructed byte-for-literal from their bound
source tables, retaining row order, original models and identities. Every
positive is checked against18original observation groups, dictionary, injection,
alphabet, code bound, chosen rows and unrestricted completion count. Formal
construction uses both independent code procedures and a checked full extension.
Fresh and combined counts remain ordinary12P/4U, formal10P/6U. There are no
new positives or lost old positives. Nineteen fixtures/all five audit gates pass.

Replay body {s['seconds']:.6f}s; audit {a['seconds']:.6f}s. Detailed node/time
comparisons are descriptive only. Every terminal storage guard is clean.
No native search, model/vocabulary/code-bound change, protected/image exposure,
GPU, Azure, publication or contact. A selected ambiguous key never excludes
the formal family; unrestricted completion counts are not UD counts.

Sources: [protocol](../experiments/E628_BLIND_CONTROL_BITSET_REPLAY_PROTOCOL.md),
[audit](../results/E628/v1/independent_control_replay_audit.json),
[descriptive comparisons](../results/E628/v1/descriptive_baseline_comparison.json).
''',encoding='utf8');dump(Path('results/E628/retention_validation.json'),dict(status='pass_blind_control_bitset_replay',all_complete=True,models=16,ordinary_possible=12,ordinary_unknown=4,formal_possible=10,fixtures=19,new_controls_solved=0,paired_positive_witnesses_identical=12));print(seal('E628',p.as_posix(),'E628same-table optimized controls retain12P/4U and10formal constructions;all12completed witnesses identical,19fixtures/audit pass. No additional controls solved.',[],'Adaptive same-input control replay, deterministic completed witnesses and preserved censors',b))
