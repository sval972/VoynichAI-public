from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E458_preregistration.json');f=load('data/metadata/E458_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
s=load('results/E458/v1/summary.json');a=load('results/E458/v1/independent_native_pixel_audit.json');assert a['status']=='pass' and s['pixel_agreement_accepted'] and s['E456_primary_refusal_preserved'];check_guard('E458_NATIVE_PIXELS');check_guard('E458_NATIVE_PIXEL_AUDIT')
report='reports/E458_NATIVE_FIXED_PIXEL_ALIGNMENT_REPORT.md'
Path(report).write_text('''# E458 — Independent pixel evidence supports the frozen candidate alignment

The new, separately registered pixel test passes. It supports the E456 candidate reference-to-whole-processed pose, while E456 itself remains refused under its original keypoint-support gates. No pose, mask, threshold, patch or source changed after registration. This is a source-frame finding, not decipherment or evidence for a language.

All 421 fixed 32×32 patches in six odd cells are retained. Candidate median cell correlation is 0.959184, with every patch defined. The fixed +64 target-pixel alternative scores −0.043812, with 98.8124% defined; the published nominal pose scores −0.112120, with all patches defined. Median paired candidate-versus-shifted cell gap is 1.009508. The separately registered nominal comparison is supported: candidate score exceeds nominal by 1.071303, above the fixed 0.10 threshold. These are correlations, not probabilities or confidence percentages.

P1 passes all unchanged gates qualified in E457: at least 20 patches and six cells, at least 90% defined for both principal poses, candidate cell score at least 0.60, paired cell gap at least 0.30. Source-only patch selection and complete odd-cell containment are unchanged. Patches overlap and are dependent; no independent-sample significance or uncertainty calibration is claimed. Undefined wrong-pose records remain in the analysis with their declared sentinel.

Twelve scientific fixtures pass. Completed outputs were bound before audit. A separate scalar implementation reproduced 1,293,312 target pixel samples and 1,263 correlations, maximum discrepancy 1.17097443e−11, below 1e−10. Selection, coordinate sampling, grouping and gates agree. The decoder and original native images are shared; this is independent numerical verification, not independent photography, paleography or replication. The producer body took 1.30 seconds; guarded producer and audit completed without physical storage events.

Observation: the frozen candidate matches processed writing pixels far better than the two fixed alternatives. Inference: this provides additional evidence for the candidate source-frame alignment and explains why the published-coordinate projection can land away from handwriting. Limits: TRAIN imagery has been reused during method development; this is not a blind native validation. Two alternatives do not exhaust every possible pose. Author processing, dated tracing version and pixel-edge annotation convention remain unverified. E455 contains retained extreme keypoint outliers; global image evidence does not certify each local glyph boundary. No manual views, outline transfer, class strings, transcription, protected native values, model updates or original-unit truth were introduced here.

Next: register one exploratory projection of the same unchanged ID1 outline through the pixel-supported candidate, E455 whole-processed-to-viewer map and E442 viewer-to-institutional map. Freeze geometry and local diagnostic scope before two fixed views. Preserve the older nominal projection and all refused experiments. Local fit/check coverage must be disclosed; a successful display cannot turn an author tracing into an independently established linguistic unit.

## Plain-language explanation

**Question.** Have we found where this processed patch of writing belongs in the manuscript picture?

**Approach.** We compared many fixed small patches at the proposed location, at a deliberately shifted location and at the published location. The rules were tested on controlled examples before this manuscript check.

**Findings.** The proposed location matches very well; both alternatives match poorly. A second calculation independently confirmed the numbers.

**Limitations.** This helps place the writing on the page. It does not read letters or establish their meaning, and exact tracing boundaries still need inspection. The score is a similarity measure, not a percentage chance that we have solved the script.

**Next step.** Inspect one already selected outline at its newly supported position in the original manuscript image, with its uncertainty recorded.

[Protocol](../experiments/E458_FROZEN_NATIVE_PIXEL_EVIDENCE_PROTOCOL.md), [metrics](../results/E458/v1/metrics.json), [audit](../results/E458/v1/independent_native_pixel_audit.json).
''',encoding='utf8')
dump(Path('results/E458/retention_validation.json'),dict(status='pass_new_pixel_evidence',pixel_agreement_accepted=True,E456_primary_refusal_preserved=True,patches=421,cells=6,scalar_samples=1293312,scalar_correlations=1263,native_role='TRAIN',manual_views=0,physical_unit_truth=False))
print(dict(sealed=seal('E458',report,'E458 fixed native pixel evidence supports candidate:421 patches/six cells score0.959 versus shifted−0.044 and nominal−0.112; independent1293312samples/1263correlations pass. E456keypoint refusal unchanged. Next fixed same-ID1 projection, no reading claim.',['tools/E458_working_pose.py','tests/test_E458_working_pose.py'],'New pixel evidence with original keypoint refusal and all alternatives preserved',bindings)))
