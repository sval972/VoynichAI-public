from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E478_preregistration.json');f=load('data/metadata/E478_completed_outputs_binding_v1.json')
bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
check_guard('E478_NATIVE_TRANSFER');check_guard('E478_NATIVE_TRANSFER_AUDIT')
a=load('results/E478/v1/independent_canary_audit.json');s=load('results/E478/v1/canary_summary.json')
metrics=load('results/E478/v1/endpoint_metrics.json');rows=load('results/E478/v1/case_manifest.json')
assert a['status']=='pass_implementation' and not s['provisional_usefulness']
timing={name:sum(v['kind']=='source' and v['target_timing']['literal']['status']==name for v in rows)
        for name in ['FEASIBLE','TIMING_INFEASIBLE','UNENCODABLE']}
report='reports/E478_NATIVE_WEAK_LABEL_TRANSFER_CANARY_REPORT.md'
Path(report).write_text('''# E478 — The unchanged known-script reader fails native weak-label transfer

All47source contexts and94blank controls completed, with no model updates or decoder errors. Literal agreement with the proposed edited-EVA labels has150edit errors across188typed characters:79.7872%. Only one complete proposed label is matched exactly, and three source contexts decode empty. The frozen35%error usefulness gate fails.

Fixed mismatched labels produce225/188errors (119.6809%); insertions can make an edit-error ratio exceed100%. The mismatch gap is75/188, approximately39.89percentage points, passing its fixed20-point gate. Both47white and47median-gray backgrounds decode empty. Those positive controls establish some differential agreement and absence of blank hallucinations under this setup; they do not override poor provisional-label accuracy or establish an alphabet.

'''+f"Literal target timing states: {timing}. "+'''
All cases and repeated-label coincidences are retained. NFD is secondary and leaves the pooled error counts unchanged. The known-script model, strict codec and preprocessing are exactly those previously qualified, with only the preregistered float-to-uint8 quantization applied to the stored contexts. No word-specific correction, vocabulary or confidence-based selection was used.

Ten correctness fixtures passed. The independent audit separately reconstructed quantization and preprocessing tensors, replayed all141probability sequences/greedy paths exactly (maximum difference0), verified separate edit-distance calculations, target timings and unchanged model weights. This is an implementation audit. The shared model/codec/Pillow/decoder remain disclosed; native labels are not independent ground truth.

Potential causes include known-script training, edited notation, broad contexts with neighboring marks, geometry and material differences. This experiment does not isolate those causes. It provides no language/cipher rejection, sound values, meanings or translation accuracy. The raw-context zero-update transfer branch is closed without a crop, contrast or width sweep.

Outputs were bound before audit. Producer body61.81seconds, guarded run156.26seconds including startup integrity/import work; audit body16.45seconds, guarded audit29.52seconds. All guarded storage checks were clean. New recognition artifacts occupy3,929,256bytes. CPUone thread, no requestedGPU, cloud, network, install, model training or manual views. Same f85_f86TRAINsource only; protected native text and FINALremain closed.

Next carry the failed native transfer and successful known-key controls into the internal methods addendum. Further native recognition requires an independently justified source/word/label question; provisional image alignment cannot become a translation by model agreement.

## Plain-language explanation

**Question.** Can the handwriting reader that works on known medieval text also read these manuscript contexts?

**Approach.** We used it unchanged on all47contexts, compared its output to provisional typed readings, and included blank pictures and deliberately wrong labels.

**Findings.** It makes too many errors to use as a manuscript reader. It agrees more with the proposed labels than wrong labels and stays empty on blanks, but those checks do not rescue its poor accuracy.

**Limitations.** The proposed labels and word boundaries are uncertain. This failure does not tell us the manuscript's language or explain which difference caused the reader to struggle.

**Next step.** Preserve this negative result and seek better independently grounded image/text evidence before another recognition intervention.

[Protocol](../experiments/E478_NATIVE_WEAK_LABEL_TRANSFER_CANARY_PROTOCOL.md), [all metrics](../results/E478/v1/endpoint_metrics.json), [independent audit](../results/E478/v1/independent_canary_audit.json).
''',encoding='utf8')
dump(Path('data/metadata/E478_native_exposure_record.json'),
     dict(recorded_utc=datetime.now(timezone.utc).isoformat(),physical_group='f85_f86',split='TRAIN',
          weak_annotation_labels_first_exposed_in='E473',source_vector_records=47,
          image_sampling_records=47,image_model_cases=47,synthetic_background_cases=94,
          manual_views_added=0,prior_Rosettes_manual_views=16,protected_text_access=False,
          corpus_transcription_witness_or_tokenization_changed=False,
          retrospective_exposure_reconciliation_not_pre_exposure_registration=True))
dump(Path('results/E478/retention_validation.json'),
     dict(status='pass_implementation_failed_transfer',provisional_usefulness=False,
          source_error_ratio=150/188,source_cases=47,control_cases=94,
          weights_changed=False,physical_labels_or_translation_truth=False))
print(dict(sealed=seal('E478',report,
 'E478 zero-update native transfer fails:150/188weak-label edits (79.8%); mismatch and94blank controls pass. All141outputs/tensors replay exactly; unchanged weights. Raw-context transfer branch closed.',
 ['tools/E478_context_quantization.py','tests/test_E478_context_quantization.py'],
 'Native TRAIN provisional-label zero-update transfer with negative accuracy result, not translation',bindings)))
