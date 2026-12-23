from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E405_preregistration.json');audit=load('data/metadata/E405_audit_freeze_v1.json');verify_bindings(reg['bindings']);verify_bindings(audit['bindings']);a=load('results/E405/v1/independent_validation.json');s=load('results/E405/v1/summary.json');assert a['status']=='pass' and a['predictions']==dict(P1='PASS',P2='FAIL',P3='FAIL',P4='PASS',P5='PASS') and not s['joint_TRAIN_readiness']
for tag in ['E405_controlled_GPU_producer_v1','E405_controlled_GPU_independent_v1']:check_guard(tag)
report='reports/E405_CONTROLLED_MEDIEVAL_GPU_LEARNING_REPORT.md'
Path(report).write_text('''# E405 — Longer controlled medieval learning still collapses to blanks

The fixed80-epoch paired/mispaired experiment completed all10,240 updates. P1/P4/P5 pass; P2/P3 fail. Both endpoint models decode empty strings for all32 real TRAIN lines:4,446 character edits /4,446 target codepoints, CER100%, zero exact lines. Correct image/label pairing does not produce a recognition advantage over the deliberately mismatched control under this fixed configuration. All32 white and32 median-intensity backgrounds decode empty in both arms. Joint TRAIN readiness fails; protected evaluation remains closed.

This uses unchanged E402 raw labels/alphabet/full height32 views and E403 finer horizontal timing; all32 are newly length-feasible, including the preserved old row16 failure. First feasible cyclic donor rotation is7, with unchanged target frequencies and distinct recipient labels. Both79,924-parameter networks start identically, with seed405001 and frozen80 orders. Each arm receives5,120 source/white updates; fixed Adam0.001, clip5, GPUfloat32 network and E404 CPUfloat64 CTC. No endpoint selection, language model, beam search, normalization, cropping, protected evaluation or native data. The final epoch mean source losses are3.06109 paired and3.25623 mispaired. Lower loss does not yield readable predictions and cannot certify visual recognition.

The independent audit checks every update's order, role, donor, positive finite cost and gradient norm; hashes all17 model/optimizer checkpoints and checks finite moments plus exact optimizer step counts. Initial weights match the declared seed. All384 initial/endpoint source/white/median emissions replay exactly on the same GPU; independently decoded characters, edit distances and aggregate scores agree. NumPyfloat64 CTC per-target costs differ by at most1.06582e-14. The full10,240-gradient/optimizer trajectory is not independently replayed; checkpoint structure and emission replay are the narrower verified claims. Six scientific fixtures passed before source tensors.

All nominal cases, negative outcomes, per-update records, donor plans, epoch orders, initial/end logits and17 checkpoints are retained. Producer guard325.76s (about5.4min, faster than8–20min advance estimate); independent guard15.03s; both physical event checks clean. No runtime cap, physical fault or Azure requirement. Source row values are reused from E402 exports, without a new Parquet codec pass; only32 TRAIN values enter research. Native47/28/26 and CATMuS70/5/5 allocations remain; protected research values stay closed. This does not establish the cause of collapse, generalization, manuscript graphic units, a key or translation. E402/E403 failures are unchanged.

## Plain-language explanation

**Question.** Does this image reader learn to read real medieval handwriting when trained longer, and does matching each image to its correct text matter?

**Approach.** We trained two identical small readers for a fixed number of steps. One saw the correct text; the other saw another line's text. We also taught them that blank backgrounds contain no text, and checked their saved outputs independently.

**Findings.** Both learned to return nothing on blank backgrounds, but they also returned nothing on every real line. The correctly paired reader had a lower training loss, yet it still could not read. This test failed its recognition requirements.

**Limitations.** This is one small model and one fixed training setup. The failure does not show that medieval handwriting or Voynich cannot be read; it shows this setup is not ready. We have not tested unseen lines, and no manuscript translation follows from this experiment.

**Next step.** Diagnose whether the loss, resolution or learning setup explains the blank readings using the preserved TRAIN outputs and controlled tests. Keep unseen data closed until a separately registered model passes readiness controls. Continue native-text mechanism research independently.
''',encoding='utf8')
dump(Path('results/E405/retention_validation.json'),dict(status='pass',all10240_updates_17_checkpoints_384_emissions_and32_nominal_cases_preserved=True,predictions=a['predictions'],failed_readiness_and_blank_collapse_retained=True,protected_values_stay_closed=True,no_native_key_units_language_or_translation_claim=True,artifact_bytes=s['artifact_bytes'],CUDA_allocated_peak=s['CUDA_peak_allocated_bytes'],CUDA_reserved_peak=s['CUDA_peak_reserved_bytes'],whole_device_peak_not_measured=True))
bindings=dict(reg['bindings']);bindings.update(audit['bindings']);bindings['data/metadata/E405_audit_freeze_v1.json']=sha('data/metadata/E405_audit_freeze_v1.json')
note='E405 controlled medieval GPU learning:P1/P4/P5 PASS,P2/P3 FAIL.80epochs/10,240updates/17checkpoints; paired and mispaired all32 TRAIN source lines blank/CER100%, backgrounds empty.384 emissions replay exactly/CTCdelta<=1.07e-14/draw audit/clean guards; readiness fails/protected closed. Lowerloss is not reading; next registered diagnosis plus native block controls.'
print(dict(status='sealed',paths=seal('E405',report,note,['tests/test_E405_controlled_learning.py'],'Fixed paired/mispaired TRAIN learning negative result, protected/native values closed',bindings)))
