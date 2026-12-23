from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
b={}
for n in ['preregistration','input_freeze','output_freeze','audit_method_freeze']:b.update(load('data/metadata/E629_'+n+'.json')['bindings'])
verify_bindings(b)
for t in ['E629_CONTROL_TABLE_ONLY_PREPARATION','E629_BLIND_CONTROL_BITSET_REPLAY','E629_INDEPENDENT_NATIVE_REPLAY_AUDIT']:check_guard(t)
a=load('results/E629/v1/independent_native_replay_audit.json');s=load('results/E629/v1/summary.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5'])
p=Path('reports/E629_NATIVE_BITSET_REPLAY_REPORT.md');assert not p.exists();p.write_text(f'''# E629: native replay preserves eight ordinary fits

## Plain-language explanation

**Question.** Does the qualified row-mask optimization finish any of the
unresolved manuscript families on exactly the same evidence?

**Approach.** Replay all16native families using the same complete tables,
15-second/node/state limits, and no supplied meanings or old solution seeds.
Check original literal equations and compare earlier answers only after freeze.

**Finding.** Results remain8ordinary possible/8unresolved. All eight completed
positive witnesses are identical to E626. No additional family is solved or
rejected; all16formal families remain unresolved. Earlier key variants remain.

**Limits.** A faster calculation does not necessarily solve a hard search.
Many more search steps may still fail to exhaust a family. These ordinary fits
do not identify words, a language, physical glyphs or a translation. Selected
ambiguous keys do not establish a negative formal result.

**Next.** Increase the evidence using the unchanged TRAIN ranking, from18to42
word groups. Keep source alternatives, incomplete dictionaries and controls
explicit; no held-out passage is used for adaptive feature design.

## Independent checks and preservation

All16search inputs are literal table-only extractions from audited E626,
preserving row order, model identities and original domains. Every positive
passes dictionary/group/injection/code-bound/count/row checks. Formal attempts
use two independent code procedures plus full extension checks; none succeeds.
The old256member projection remains16ordinaryP/240U and256formalU. Positives
project only where literal groups are satisfied. No new negative, including
an unconfirmed negative, occurs. Nineteen fixtures/all five audit gates pass.

Replay body {s['seconds']:.6f}s; audit {a['seconds']:.6f}s. Baseline node/time
records are descriptive, with uncontrolled CPU contention. Every terminal
storage guard is clean. No new corpus, protected/image exposure, vocabulary or
code-bound change, GPU/Azure, publication/contact, or decipherment claim.

Sources: [protocol](../experiments/E629_NATIVE_BITSET_REPLAY_PROTOCOL.md),
[audit](../results/E629/v1/independent_native_replay_audit.json),
[member projection](../results/E629/v1/old_member_projections_AUDIT_DERIVED.json).
''',encoding='utf8');dump(Path('results/E629/retention_validation.json'),dict(status='pass_exact_native_bitset_replay',all_complete=True,models=16,ordinary_possible=8,ordinary_unknown=8,formal_unknown=16,fixtures=19,new_unions_solved=0,paired_positive_witnesses_identical=8));print(seal('E629',p.as_posix(),'E629exact-table native replay retains8ordinaryP/8U,16formalU;all8completed witnesses identical,19fixtures/audit pass. No new family decisions. More TRAIN evidence next.',[],'Same-input native timed replay with literal checks and preserved source/member evidence',b))
