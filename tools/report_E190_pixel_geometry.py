from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E190/v1');v=load(O/'validation_v2.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E190_pixel_geometry_learning_v2.py');s=load(O/'summary.json');p=Path('reports/E190_PIXEL_GEOMETRY_LEARNING_REPORT.md');assert not p.exists()
t='''# E190 — Varied training widths greatly improve invented-symbol reading

2026-10-04. Adaptive source-free engineering experiment. No historical or Voynich pixels or text used.

## Question and approach

The previous readers could learn wide invented symbols but made many errors when character widths and gaps changed. We compared two whole local reader architectures, each trained either on wide symbols alone or on alternating wide and variable geometry. One reader uses 41 coarse image measurements; the other uses a small convolutional pixel path. Their parameter budgets are approximately equal, but their initialization, receptive fields and operations differ, so this is not an isolated causal test of pixel resolution.

All four models started fresh, used the same fixed .001 learning rate and completed 300 rounds: 14,400 updates each, 57,600 total. Training contained 24 invented label sequences and matched empty images; probe sequences were never fitted. IDs2–5 remain opaque, with no assigned letters or sounds. The already exposed E186 probes are reused adaptive engineering material, not independent confirmation. Each model was evaluated at the fixed final round on all 202 rows, producing 808 saved emission matrices and outputs.

## Complete endpoint results

CER is the number of insertions, deletions and substitutions divided by the reference symbol count. Empty cases have no CER denominator; their nonempty outputs are still errors.

| Arm | Row group | Lines | Reference symbols | Edit errors | CER % | Exact lines | Empty outputs |
|---|---|---:|---:|---:|---:|---:|---:|
'''
expected=[]
for arm,groups in s['arms'].items():
 for role in ('FIT','FIT_variable','PROBE_wide','PROBE_variable','EMPTY_white','EMPTY_noise8'):
  z=groups[role];row=[arm,role,str(z['lines']),str(z['reference_labels']),str(z['edit_errors']),'N/A' if z['CER'] is None else f"{100*z['CER']:.6f}",str(z['exact_lines']),str(z['empty_decodes'])];expected.append(row);t+='| '+' | '.join(row)+' |\n'
t+='''
Both mixed-geometry arms pass every registered readiness conjunct: all 24 wide and all 24 variable FIT lines exact, at most9/192 errors in each probe geometry, and all13 white cases empty. Both also meet the separately registered minimum reduction of10 variable-probe errors. Coarse errors fall from51/192 to1/192; pixel errors fall from48/192 to0/192. All wide probes are exact, and all13 noise controls decode empty for every arm.

**Observation:** this fixed training-coverage intervention largely removes the combined width/gap failure on these idealized probes. **Inference:** varied training geometry is a useful engineering lead. **Unresolved:** whether it helps handwriting, how much comes from width versus gap coverage, and whether this tiny symbol task predicts performance on genuine glyphs. A zero-error probe does not certify recognition of unknown writing or meaning. No architecture or checkpoint was selected on CAL.

## Original replay failure and explicit correction

The original version1 verifier fails its bit-exact replay gate. Its script, log, guard and failed comparison remain preserved; version1 validation is absent. The first194 saved update records agree, then round2/coarse_mixed/FIT_variable003 loss differs by about4.70e-8 and gradient norm by about6.97e-8.

The diagnostic demonstrates that the verifier's default NumPy copy changed the source feature arrays from Fortran to C layout. Torch inherited the changed strides. On a fixed 48-update state, preserving the original layout gives the original loss and changing it gives the discrepant loss. Module and separately written functional graphs agree through384 paired updates when their inputs have the same layout. The diagnostic does not imply that every GPU discrepancy has this cause.

Version2 was registered and locally committed before its full replay. It changes only the reconstruction copy to preserve array order, writes a distinct validation file and retains the original exact-match and probability gates. No production training, raster, target, checkpoint, output, threshold or numerical tolerance was changed. The original failure is not retroactively passed.

## Verification, resources and remaining limits

Version2 independently reconstructs all202 rasters and metadata, preserves all174 inherited E186 arrays, and checks scalar image features. It replays all57,600 update records and all16 full parameter/Adam checkpoints bit-exactly using a separate functional forward/update orchestration. All808 endpoint emissions match exactly. Independent greedy/edit calculations and1,616 explicit CTC graph probabilities reproduce every metric and prediction. Both implementations share PyTorch primitives and Adam; direct NumPy and finite-difference fixtures supply arithmetic checks, not a second independent GPU autograd library.

All31 scientific fixtures pass. Prior sealed sources and raw runtime wheels retain their hashes. Training took about250seconds, used about70MB peak allocated CUDA tensors/workspaces and produced about8.5MB of artifacts before verification; GPU context memory is additional. Storage guards report no new faults. No Azure resources, external weights or new source acquisition were used.

## Plain-language explanation

**Question.** Can a reader handle the same invented signs when they are narrower, wider or spaced differently?

**Approach.** We trained four small readers. Two saw only one style of spacing; two practiced on varied widths and gaps. We then tested sequences they had not trained on, retaining every result.

**Findings.** Practicing on varied geometry helped both readers substantially. Errors on the changed geometry fell from roughly one in four symbols to one error for the coarse reader and none for the pixel reader. Both also learned to return no text on the tested empty images.

**Limits.** These are simple invented shapes, not handwriting. We also found and corrected a layout mistake in the independent checker; the failed original check remains documented. This is progress in building a reader, not a decipherment or evidence for Hebrew.

**Next step.** Register a fresh comparison on the already acquired known-script FIT images using unchanged labels, matched wrong-label controls and declared width augmentation. Test real handwriting before opening a new unseen-source or native-image evaluation.

[Protocol](../experiments/E190_pixel_geometry_protocol_v1.md), [layout amendment](../experiments/E190_tensor_layout_amendment_v2.md), [full results](../results/E190/v1/summary.json), [version2 validation](../results/E190/v1/validation_v2.json), [next design](../experiments/E191_design_brief.md).
'''
actual=[[x.strip() for x in line.split('|')[1:-1]] for line in t.splitlines() if line.startswith('| ') and not line.startswith('| Arm')];assert actual==expected and len(actual)==24
for link in re.findall(r'\]\(([^)]+)\)',t):
 if '://' not in link:assert (p.parent/link).exists(),link
p.write_text(t,encoding='utf-8');dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_and_table_audit_sha256=sha(__file__),rows_verified=24,numeric_cells_verified=136,scientific_verifier='tools/verify_E190_pixel_geometry_learning_v2.py',original_v1_fail_preserved=True));print(p)
