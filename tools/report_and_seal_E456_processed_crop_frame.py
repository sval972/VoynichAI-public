from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E456_preregistration.json');f=load('data/metadata/E456_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E456/v1/independent_frame_registration_audit.json');m=load('results/E456/v1/metrics.json');s=load('results/E456/v1/summary.json');assert a['status']=='pass' and not s['candidate_geometry_accepted'];check_guard('E456_PROCESSED_CROP_FRAME');check_guard('E456_PROCESSED_CROP_FRAME_AUDIT')
report='reports/E456_FIXED_PROCESSED_CROP_LOW_SUPPORT_REPORT.md'
Path(report).write_text('''# E456 — Consistent low-support crop candidate remains refused

N1/N3 source/fixture/exact chain/mask/replay/scalar checks pass; N2 fails. Twenty-two mutual pairs give nine fit inliers and13geometric checks, with median0.153930/p95 0.316229/max0.418061working pixels. Fit/check support spans five cells each. The candidate passes finite/positive determinant and residual gates, plus the430.334667pixel mismatch gap, but fails preregistered30inlier/20check/6fit-cell/6check-cell requirements. It is a preserved low-support hypothesis, not an accepted map. No gate relaxed or outline transferred.

Same original reference3600×3551 against explicit whole-page processed2412×2375 source, both ordinary grayscale. Target context[761,718,1678,1625],917×907, derived mechanically from the earlier fixed Yale context through checked E442/E455image links. Source working1536×1515/target917×907(no upsampling). Conservative200Yale-pixel prior margin converts to69processed pixels. E452eligible-before-cap settings and source erosion unchanged; no parameter/area sweep.

Candidate original reference→processed relation is approximately x=0.207760628*ref_x+0.000012525*ref_y+843.781831; y=−0.000024674*ref_x+0.207852271*ref_y+801.779301. Full-precision artifact is authoritative; this candidate remains UNQUALIFIED. It differs from published crop scale/origin, which supports a frame-gap hypothesis only at the exploratory level. Neither this map nor the nominal one is original glyph truth.

Twenty-seven fixtures pass. Independently derive3×3fraction frame chain/context/margin, check all6,317,518mask pixels via scalar-form inverse/integral morphology, replay17bundle arrays and independently compute22scalar residuals/statistics/gates/original frame composition<=1e-10. Candidate/outputs bound before check metrics/audit. Shared Pillow/OpenCVfeature/fit replay explicit. Producer/audit guards7.03/4.96seconds, no physical storage faults. No manual views, annotations/class/transcription/protected values, source/corpus/model edits, GPU/Azure/network/contact/publication/reset.

Inference: this source route supplies stronger partial geometric evidence than the prior limited attempts, but it does not meet the frozen support standard. Small consistent sets can still mislead, especially repeated forms/biased masks. Next: separately qualify pixel-patch agreement on known positives, wrong maps, unrelated and repeating images before applying it to this candidate. This is additional evidence testing, not changing E456gates or retrospectively declaring success. A new check must be allowed to reject the candidate; local glyph boundaries/meanings remain unknown.

## Plain-language explanation

**Question.** Can the cropped reference be located in the now-linked processed page picture?

**Approach.** We matched the fixed sources using the controlled area-selection method and kept the original acceptance rules.

**Findings.** Twenty-two details fit one map closely, but there are too few fit/check points and too little grid coverage to pass our rules. The map remains a hypothesis.

**Limitations.** A small consistent set can create false confidence, and no original letter boundary or reading is established. We did not move any outline using this map.

**Next step.** Test a separate pixel-agreement check on controlled examples before letting it examine this low-support candidate.

[Protocol](../experiments/E456_FIXED_PROCESSED_CROP_FRAME_PROTOCOL.md), [metrics](../results/E456/v1/metrics.json), [unqualified candidate](../results/E456/v1/original_frame_candidate.json), [audit](../results/E456/v1/independent_frame_registration_audit.json).
''',encoding='utf8')
dump(Path('results/E456/retention_validation.json'),dict(status='pass_retention_low_support_processed_candidate_refused',candidate_geometry_accepted=False,mutual_matches=22,fit_inliers=9,check_pairs=13,fit_cells=5,check_cells=5,check_median=m['check_median_pixels'],check_p95=m['check_p95_pixels'],mask_pixels_checked=6317518,manual_views=0,annotations_transferred=0,physical_units='NOT_READY'))
print(dict(sealed=seal('E456',report,'E456 processed-crop candidate remains refused:27fixtures/17array replays/all6317518mask pixels pass;22matches/9inliers/13checks in5cells, median0.154px but support gates fail. Next separately qualified pixel evidence, no gate relaxation or transfer.',['tools/E453_working_eligibility.py','tests/test_E453_working_eligibility.py','tools/E453_mask_audit.py','tests/test_E453_mask_audit.py','tests/test_E456_exact_frame_chain.py','src/imaging/eligible_affine_registration.py','tests/test_eligible_affine_registration.py','src/imaging/affine_frame_registration.py','tests/test_affine_frame_registration.py'],'Low-support candidate preserved as hypothesis; primary geometric refusal unchanged',bindings)))
