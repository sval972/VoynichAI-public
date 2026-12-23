from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for s in ['data/metadata/E563_preregistration.json','data/metadata/E563_output_freeze.json']:bindings.update(load(s)['bindings'])
verify_bindings(bindings);check_guard('E563_UNSIGNED_OPTICAL_SYNTHETIC_CONTROLS');check_guard('E563_INDEPENDENT_UNSIGNED_GEOMETRY_AUDIT');summary=load('results/E563/v1/summary.json');a=load('results/E563/v1/independent_registration_audit.json');assert summary['joint_registered_control_readiness'] and a['joint_registered_control_readiness'];rows=[load('results/E563/v1/'+n+'/metrics.json') for n in load('data/metadata/E563_preregistration.json')['cases']];table='\n'.join('| '+r['case']+' | '+r['status']+' | '+str(r['true_probe_max_error_pixels'])+' |' for r in rows)
report='reports/E563_UNSIGNED_OPTICAL_GEOMETRY_QUALIFICATION_REPORT.md';assert not Path(report).exists();Path(report).write_text(f'''# E563 — Unsigned optical decoding and fixed matching qualify on controls

P1–P4 pass jointly: twelve fixtures, three positive known maps, three negative refusals and independent audit. No native optical image pixels were opened. The three accepted synthetic maps have maximum nine-probe errors0.02993,0.07395and0.50097pixels, all below the frozen2-pixel limit. Quarter-turn recovery is less exact than the first two transforms; it is retained without tuning. The flat blank refuses at contrast preparation; unrelated and repeating images refuse matching.

| Case | Decision | Planted-map maximum error, pixels |
|---|---|---:|
{table}

The conservative reader accepts only the declared single-strip/uncompressed/orientation1/16-bit grayscale layout with exact file extent. Original samples remain uint16. [TIFF6 section19, printed page80](https://www.itu.int/itudoc/itu-t/com16/tiff-fx/docs/tiff6.pdf) specifies unsigned samples as the default when SampleFormat is absent; the reader records that interpretation explicitly instead of rewriting source metadata. The saved web representation and its hash are retained, not claimed byte-identical to a local original PDF. Earlier metadata-only reports remain unchanged.

The geometry derivative uses fixed1%floor/99%ceil integer ranks, clipping and linear integer conversion, then the existing longest-side1536Lanczos rule. It is not calibrated photometry or an ink measurement. No tone sweep, crop, feature-eligibility mask or fitting change. The E441 detector, strict mutual ratios, checkerboard fit/check partition, RANSAC and acceptance gates remain unchanged. No check correspondence is discarded to improve the result. Fits were bound before evaluation and complete outcomes before audit.

The independent audit uses Pillow to read all planted raw samples, full sorted scalar tone arithmetic, exact OpenCV array replay and inherited independent scalar geometry/quantile/probe checks. Shared Pillow/OpenCV kernels are disclosed; there is no independent SIFT implementation or physical-image guarantee. The initial fixture writer's missing channel tag caused three errors before registration; original fixture/stderr remain, writer now states the tag, strict reader unchanged. No native pixel had been opened. Both physical disk guards are clean; producer body about7seconds and audit about9seconds.

## Plain-language explanation

**Question.** Can we handle the high-bit-depth optical file correctly and use a fixed method to match it geometrically?

**Approach.** We tested artificial images with known transformations and images that should fail. We also checked the exact pixel values and the contrast conversion separately.

**Findings.** All planned controls behave as expected, including a90-degree turn. Blank, unrelated and repeating examples do not receive an accepted match.

**Limitations.** Artificial textures are easier than some manuscript photographs. A real-image refusal would mean this method did not qualify the pair, not that the photographs are unrelated. A match would still not translate any writing.

**Next step.** Apply this exact pipeline once to the frozen raw f1r file and existing primary Yale f1r scan. Freeze the fit before evaluating separate geometric-check points. Transfer no mark location or detailed view until the result has been audited.
''',encoding='utf8');dump(Path('results/E563/retention_validation.json'),dict(status='pass_unsigned_optical_sourcefree_qualification',P1=True,P2=True,P3=True,P4=True,no_native_pixels=True));extras=['src/imaging/single_strip_u16.py','tests/test_single_strip_u16.py'];print(dict(sealed=seal('E563',report,'E563 twelve fixtures and six source-free controls qualify unsigned16 handling/fixed geometry; three known maps pass, three negatives refuse, independent sample/tone/scalar audit passes. No native pixels.',extras,'Source-free software and geometric qualification before native optical use',bindings)))
