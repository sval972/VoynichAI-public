from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E451_preregistration.json');f=load('data/metadata/E451_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
s=load('results/E451/v1/summary.json');a=load('results/E451/v1/independent_coverage_audit.json');assert a['status']=='pass';check_guard('E451_FEATURE_COVERAGE');check_guard('E451_COVERAGE_AUDIT')
report='reports/E451_FIXED_FEATURE_COVERAGE_REPORT.md'
Path(report).write_text('''# E451 — Most capped target features lie outside nominal reference support

D1/D3 exact source/fixture/fraction-coordinate/support checks pass. D2 strong nominal competition prediction SUPPORTED:74/3000target keypoints (2.4667%) fall in nominal writing-only support, below the preregistered10%. Source2287/2584features (88.5062%) fall in actual reference support. This is a conditional detector-allocation observation, not a proven cause of failed matching or an accepted reference→original map.

Reference support is original grayscale>16,1,523,273/12,783,600pixels (11.9158%). All frozen E447 features retained; no redetection/refit/view. Source out-of-frame0; nominally mapped target out-of-frame346, kept in denominator and reported. Mapping uses exact declared CSV fractions/E442 estimated decimal coefficients with explicit pixel-center/edge conversion; reference frame remains unqualified. Source thresholds and10%prediction were frozen before counts, no sweep.

Six scientific fixtures pass. Audit independently derives nominal center map through CSVreader/scalar fractions and checks all5,584coordinates, nearest-pixel membership, counts and support bytes; maximum coordinate discrepancy'''+str(a['max_coordinate_discrepancy'])+'''<=1e-9. Pillow decode/grayscale shared. Completed outputs bound before audit. Producer/audit guards3.05/2.94seconds, no physical storage events. No image/pixel changes, new descriptors, class/word/glyph labels, protected values, model/witness/tokenization changes, GPU/Azure/network/contact/publication/reset.

Inference: under the nominal map, target feature capacity is overwhelmingly spent on content absent from the reference. Alternative actual geometry/version uncertainty remains. A mask could prioritize useful details, but this result does not establish that a particular mask or matcher will recover the true location. Next: source-free qualification of eligibility-before-cap detection and fixed missing-area controls before any native masked trial. No expanding matching thresholds or choosing a pleasing outline.

## Plain-language explanation

**Question.** Is the image matcher looking at comparable parts of the two pictures?

**Approach.** We counted where its already selected details lie relative to the reference's retained writing band, using the recorded nominal map.

**Findings.** Almost89% of reference details lie in its retained band, but only about2.5% of original-image details fall in the corresponding nominal band. Most selected original details are elsewhere.

**Limitations.** The map used for this count is still unconfirmed. The count suggests a matching obstacle; it does not prove the cause or read a character.

**Next step.** Test a controlled method that selects details within eligible areas before limiting their number, then consider one frozen real-image trial.

[Protocol](../experiments/E451_FIXED_FEATURE_COVERAGE_PROTOCOL.md), [summary](../results/E451/v1/summary.json), [audit](../results/E451/v1/independent_coverage_audit.json).
''',encoding='utf8')
dump(Path('results/E451/retention_validation.json'),dict(status='pass_nominal_coverage_diagnosis',registered_prediction_met=s['registered_prediction_met'],source_support=2287,source_keypoints=2584,target_nominal_support=74,target_keypoints=3000,point_checks=5584,new_fit_or_detection_or_views=0,physical_unit_truth='UNKNOWN'))
print(dict(sealed=seal('E451',report,'E451 detector coverage:6fixtures/5584independent fraction-coordinate checks pass; source2287/2584support vs nominaltarget74/3000(2.47%). Strong nominal competition supported, no true frame established. Next source-free eligibility-before-cap controls.',['src/imaging/feature_support_coverage.py','tests/test_feature_support_coverage.py'],'Conditional detector coverage under unqualified reference map, not causal or unit truth',bindings)))
