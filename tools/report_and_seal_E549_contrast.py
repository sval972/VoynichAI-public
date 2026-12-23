from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E549_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E549_native_input_binding.json')['bindings'],**load('data/metadata/E549_output_binding.json')['bindings']};verify_bindings(bindings)
for tag in ['E549_SOURCEFREE_BOX_CONTRAST_QUALIFICATION','E549_FIXED_F1R_BOX_CONTRAST','E549_INDEPENDENT_NATIVE_CONTRAST_AUDIT']:check_guard(tag)
audit=load('results/E549/v1/independent_scalar_contrast_audit.json');assert audit['status']=='pass';s=load('results/E549/v1/summary.json');report='reports/E549_F1R_BOX_PLACEMENT_DIAGNOSTIC_REPORT.md';assert not Path(report).exists()
table='\n'.join('| '+name+' | '+format(value,'.8f')+' |' for name,value in s['route_means'].items())
Path(report).write_text(f'''# E549 — All15 fixed f1r annotation-box photographic diagnostics

Status **{s['status']}**. Registered P1 H-minus-y strictly greatest mean contrast: **{s['P1']}**. Registered P2 at least12strict paired wins over unflipped-y: **{s['P2']}**, observed **{s['H_minus_y_strict_paired_wins']}**. All15already-admitted image210 annotations were fixed before their crop views; no favorable subset was chosen. No source category, graph, character label or transcription was opened.

| Fixed coordinate route | Mean moat-minus-core gray level |
|---|---:|
{table}

The measurement compares each core's mean integer-weighted luminance with the surrounding3x3-box rectangle minus the core. Positive values mean darker core. The four fixed routes retain identical box sizes. Any refused route makes aggregate predictions NOT_EVALUATED rather than silently dropping a row. All raw sums, areas, scores and identities are retained in results/E549/v1/box_contrasts.json. No ink threshold, segmentation, contrast tuning, fitting or coordinate correction was used.

Ten fixtures and all512binary3x3rasters/center1x1cores agreed with a literal pixel-partition oracle before native processing. The independent native audit replayed {audit['pixels_checked']:,} scalar RGB pixel contributions, geometry and aggregate predictions without importing the production measurement; Pillow decoding is shared/disclosed. It checks arithmetic, not whether a dark region is a letter. All guards clean. No new manual views, OCR, protected pages, GPU, Azure or model fitting.

This is outcome-informed TRAIN exploration after the whole-page E548view, frozen before annotation views. Third-party boxes are selected and dependent, so15rows are not15independent samples; no inferential p-value, calibrated confidence or general script classifier is claimed. A repeated-mark synthetic control produces identical route scores: this statistic cannot prove coordinate truth. Staining, ruling, illumination, neighboring writing, clipped ink and selection bias remain alternatives. Physical primitive boundaries, composition and language remain open regardless of P1/P2.

## Plain-language explanation

**Question.** Do all the predefined boxes tend to fall on darker writing-like areas under the proposed coordinate conversion, compared with deliberately wrong conversions?

**Approach.** We compared each box with its immediate surroundings on one fixed training page, using every existing box and the same calculation for every route.

**Findings.** The outcomes and numbers above show whether the proposed conversion passed this limited photographic check; the arithmetic was independently verified.

**Limitations.** A dark patch may be writing, a stain or a drawn stroke. This does not tell us how many characters a box contains or what anything says.

**Next step.** Combine this limited diagnostic with the separately recorded fixed crop observations; resolve physical units and repeated composition using new controls rather than treating darkness as a translation.
''',encoding='utf8')
dump(Path('results/E549/retention_validation.json'),dict(status='pass_arithmetic_and_preserved_predictions',P1=s['P1'],P2=s['P2'],manual_views=0,unit_language_or_meaning_established=False))
extras=['src/imaging/box_moat_contrast.py','tests/test_box_moat_contrast.py'];print(dict(sealed=seal('E549',report,f"E549 all15fixedf1rbox contrasts: P1={s['P1']},P2={s['P2']},pairedwins={s['H_minus_y_strict_paired_wins']}; independentpixel-sum audit, no units/language/meaning certified.",extras,'One dependent TRAIN-page photographic placement diagnostic, not segmentation or decipherment',bindings)))
