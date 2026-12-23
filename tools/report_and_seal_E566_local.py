from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for s in ['data/metadata/E566_preregistration.json','data/metadata/E566_output_freeze.json']:bindings.update(load(s)['bindings'])
verify_bindings(bindings);check_guard('E566_FIXED_LOCAL_GEOMETRIC_SUPPORT');check_guard('E566_INDEPENDENT_LOCAL_GEOMETRY_AUDIT');a=load('results/E566/independent_local_geometry_audit.json');assert a['status']=='pass_scoped_local_support_and_coordinate_composition';o=load('results/E566/local_geometric_support.json');assert not o['P1'] and not o['P2'];table='\n'.join('| '+r['annotation_id']+' | '+r['map_identity']+' | '+str(r['check_pairs'])+' | '+str(r['quadrants'])+' | '+str(round(r['p95_primary_pixels'],6))+' | '+str(round(r['max_primary_pixels'],6))+' | '+r['status'].split('_')[0]+' |' for r in o['rows']);report='reports/E566_THREE_MARK_LOCAL_GEOMETRIC_SUPPORT_REPORT.md';assert not Path(report).exists();Path(report).write_text(f'''# E566 — Only1603passes both fixed local context-location checks

P1/P2 both fail as universal all-three predictions. For1601and1602, the annotation→Yale neighborhoods have only two quadrants; their optical→Yale neighborhoods have only3and5checks, below8. These are coverage failures, not demonstrated coordinate errors. All observed local residuals remain small, but sparse or one-sided evidence does not satisfy the fixed support rule. No radius, count, quadrant or residual gate was changed.

Only1603passes both maps. Its annotation neighborhood has53checks/four quadrants, p95=0.278274/max=0.357540originalYalepixels; its optical neighborhood has15/four quadrants, p95=2.222790/max=2.563963. This supports locating a context, not calibrated uncertainty or pixelwise connector alignment. The prior E552 low margin at1603remains failed; the new result does not regrade it.

| Mark | Map | Checks | Quadrants | p95 Yale pixels | Maximum | Decision |
|---|---|---:|---:|---:|---:|---|
{table}

The original three conditional H−y boxes were fixed before local selection; coordinate author intent and ink ownership remain unresolved. Centers use pixel-center conventions. Every odd-grid geometric-check target point within inclusive250Yalepixels is retained, with no residual trimming. Original maps were composed without fitting a new transformation. No new image/source/manual view occurred; failures were not dropped to claim an all-three pass.

Eight source-free fixtures pass. Outputs were frozen before independent scalar inversion/composition/selection/quadrant/residual/sorted-quantile checks across all six neighborhoods/106selected rows, within1e-8. Original feature arrays and matrices are shared inputs, not independent feature detection. Both physical disk guards are clean, seconds only. No protected corpus or language/meaning claim.

## Plain-language explanation

**Question.** Is the picture alignment supported close to each of our three already selected marks?

**Approach.** We checked a fixed-size neighborhood around each mark, requiring enough matching details on several sides and small location errors. We kept every check point.

**Findings.** Only1603has enough well-distributed checks in both links of the image chain. The other two lack enough balanced local evidence, even though their measured errors are small.

**Limitations.** Passing lets us locate a surrounding image patch. It does not certify individual-pixel comparisons or prove whether an apparent gap is a physical separation.

**Next step.** Separately freeze a limited optical-context view for1603only, retaining1601/1602failures. Keep raw16-bit pixels, display conversions and any rotated display separate. Compare appearance cautiously, without moving boxes, choosing a new mark or rewriting the earlier failed connector test.
''',encoding='utf8');dump(Path('results/E566/retention_validation.json'),dict(status='pass_local_geometry_audit_with_universal_failures_retained',P1=False,P2=False,only_target_passing_both='1603',failed_local_targets=['1601','1602'],no_new_pixels=True));print(dict(sealed=seal('E566',report,'E566 local all-three P1/P2 fail on coverage; only1603passes both fixed maps (53/15checks,four quadrants). Independent106-row audit passes; no new pixels/views or ink inference.', ['src/imaging/local_frame_support.py','tests/test_local_frame_support.py'],'Local context-location support without pixelwise ink or primitive-unit truth',bindings)))
