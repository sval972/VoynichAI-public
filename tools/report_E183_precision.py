from pathlib import Path
from datetime import datetime,timezone
import sys,json,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E183/v2');v=load(O/'validation.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E183_recurrent_precision_v2.py');report=Path('reports/E183_RECURRENT_PRECISION_REPORT.md');assert not report.exists();s=load(O/'summary.json');M=load(O/'matrix_manifest.json');D=load(O/'decimal_comparisons.json');arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');rows=[]
text='''# E183 — Frozen recurrent endpoint precision diagnosis

2026-10-03. A numerical diagnostic, not a reader improvement or decipherment. The original E177 1e-10 gate remains failed and its original validation remains absent.

## Findings

The completed E177 endpoint was held fixed. Production matrix arithmetic and an independently coded scalar forward calculation were compared on all 1,088 FIT/generated-background matrices. Five matrices exceed the original absolute emission tolerance. No matrix changes any frame argmax or collapsed greedy transcript; all original production greedy transcripts reproduce. This does not certify beam search rankings or all complete-sequence probabilities.

| Arm | Matrices | Original gate failures | Maximum emission difference | Maximum hidden difference | Changed greedy transcripts |
|---|---:|---:|---:|---:|---:|
'''
for a in arms:
 z=[m for m in M if m['arm']==a];values=[len(z),sum(not m['original_1e_10_gate_pass'] for m in z),max(m['maximum_emission_difference'] for m in z),max(m['maximum_hidden_difference'] for m in z),sum(m['greedy_changed'] for m in z)];cells=[str(x) if type(x) is int else f'{x:.12e}' for x in values];text+='| '+a+' | '+' | '.join(cells)+' |\n';rows.append(dict(table='float',key=a,values=values,cells=cells))
text+='''
The fixed selection rule takes each arm's first tolerance failure, or its first matrix if none fail. The two paired selections are FIT line fit01:000; the mismatched selections are generated backgrounds. These four cases are diagnostic selections, not an unbiased error-rate sample.

| Arm | Selected matrix | 75/100-digit maximum difference | Vector vs 100-digit | Scalar vs 100-digit | Greedy agrees in both |
|---|---:|---:|---:|---:|---|
'''
for z in D:
 values=[z['matrix'],z['precision_difference'],z['vector_maximum_reference_difference'],z['scalar_maximum_reference_difference']];cells=[str(values[0]),values[1],f'{values[2]:.12e}',f'{values[3]:.12e}'];text+='| '+z['arm']+' | '+' | '.join(cells)+' | '+str(z['vector_greedy_agrees'] and z['scalar_greedy_agrees'])+' |\n';rows.append(dict(table='decimal',key=z['arm'],values=values,cells=cells))
text+='''
All four 75/100-digit agreement predictions pass at the unchanged 1e-30 threshold. Both float implementations remain close to the high-precision result and retain the same selected greedy choices. This supports accumulated floating-point sensitivity as an explanation for the small discrepancy in these selected cases. It is an inference rather than a proof that every model computation is harmless, or an excuse to replace the original tolerance. In particular, the reader's failed accuracy/refusal predicates remain failed.

## Preservation and independent verification

The first worker was stopped after 968 matrices when Windows reported a storage event on the now-retired E disk. All v1 files and the failure guard were preserved and locally committed. After the user removed that disk, an execution-only amendment was committed before new results. Version2 reuses the fixed v1 prefix without rewriting it and adds the remaining120matrices and decimal comparisons. No weight, feature, target, original output, training schedule, selection rule or arithmetic predicate was changed.

The independent verifier reconstructs all1,088saved matrices and both directional hidden states bit-exactly. It checks four selections/eight decimal records using110-digit, reverse-ordered sums and a separately expressed tanh, at original75/100-digit equation-residual bounds1e-60/1e-70. It also checks21scientific fixtures, original greedy correspondence, all summaries, prefix/amendment hashes and earlier seals. Both new execution guards report no storage events. Diagnostic verification PASS is distinct from the original failed E177 gate.

No new corpus/source, model fitting, CAL/FINAL/native validation/test exposure, GPU or Azure resource. No translation, language-family, natural-page refusal or algorithm novelty claim.

## Plain-language explanation

**Question.** The new practice reader failed a very strict arithmetic check. Was it calculating something different, or could small rounding differences explain the failure?

**Approach.** We kept the trained reader unchanged, recalculated its outputs two different ways, and checked selected cases with much more precise numbers. We also preserved the work interrupted by the retired disk.

**Findings.** The calculations differ by tiny amounts. Five cases fail the original numerical limit, but none changes the simple character choices. The much more precise calculations agree closely. The reader still makes many recognition errors; this check has not improved it.

**Limits.** We examined only four cases at high precision. Stable simple choices do not prove that every longer candidate answer has the same probability. We have kept the original failure rather than declaring it passed.

**Next step.** Finish the separate TRAIN word-to-page allocation comparison. Any further reader audit or training change needs its own registered test; we should not train on exposed CAL examples to make this result look better.

[Protocol](../experiments/E183_recurrent_precision_protocol_v1.md), [execution amendment](../experiments/E183_execution_amendment_v2.md), [validation](../results/E183/v2/validation.json), [original failed audit](../results/E177/v1/verification_failure_v1.json), [decimal comparisons](../results/E183/v2/decimal_comparisons.json).
'''
report.write_text(text,encoding='utf-8');dump(O/'report_table_records.json',rows);print(dict(report=report.as_posix(),tables=2,rows=8,numeric_cells=36))
