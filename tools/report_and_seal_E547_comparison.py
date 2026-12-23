from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E547_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E547_qualification_output_binding.json')['bindings'],**load('data/metadata/E547_pair_input_binding.json')['bindings'],**load('data/metadata/E547_pair_output_binding.json')['bindings']};verify_bindings(bindings)
for tag in ['E547_FIXED_COMPARISON_QUALIFICATION','E547_INDEPENDENT_QUALIFICATION_GRID_AUDIT','E547_EXACT_PRIMARY_F1R_ACQUISITION','E547_FIXED_PRIMARY_NATIVE_PAIR','E547_INDEPENDENT_NATIVE_PAIR_AUDIT']:check_guard(tag)
q=load('results/E547/qualification/summary.json');audit=load('results/E547/native_pair/independent_comparison_audit.json');assert audit['status']=='pass';pair=load('results/E547/native_pair/pair_comparison.json');assert pair['status']=='pass_computation_not_semantic_validation'
report='reports/E547_FIXED_PRIMARY_NATIVE_FRAME_COMPARISON_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E547 — Fixed native-base/primary-Yale image comparison

Frozen frame0 comparison: **P1 {pair['P1']}**; **P2 {pair['P2']}**. All metrics are saved in results/E547/native_pair/pair_comparison.json. No rotation, mirror, offset, crop, fitted transform or alternate page was chosen after seeing results. The primary JPEG is the exact canonical resource declared by the pinned Yale manifest for f1r/canvas1006076; source receipts, raw bytes and hashes remain preserved.

Twelve source-free fixtures and four reused TRAIN-image controls qualified the statistic before the actual comparison. Each control has a same-image JPEG recompression positive and a fixed8-pixel roll negative; all eight expected diagnostic outcomes passed. The unknown-underlay E543 compoundOBJECT2 was excluded before controls. P2 requires fixed ZERO correlation>=.98 and >=.02 above all seven predefined alternatives, with no optimization. This limited photographic diagnostic is not a universal registration guarantee or semantic/folio-label proof. P1 strict pixel equality and P2 conditional limited correspondence remain distinct.

Only the E546 qualified baseframe and primary JPEG were decoded; no other TIFF main-frame/SubIFD pixels or protected pages were opened. Fixed scalar math.fsum audit independently replays every grid/control Pearson/MAE result and pixel equality/hash; shared Pillow image codecs are disclosed. No manual view, OCR, transcription, language model, graph/category interpretation or botanical identification is part of E547. Subsequent E548 observations have separate frozen geometry and exposure records. Guards clean; CPU only, no Azure.

The guard's command-line interface initially refused a nonnumeric third argument before worker execution; that operational failure is retained. Same-process entry wrappers supply auditor arguments explicitly without changing the frozen comparison/auditor logic. Two automatic approval-review service timeouts occurred before process launch and were resolved by sequential retries; neither was a source or physical-disk error.

## Plain-language explanation

**Question.** Does the annotation bundle's chosen image line up with the primary Yale scan we intend to study?

**Approach.** We compared the fixed full-size first frame against Yale's fixed image. We also checked predetermined wrong orientations and small offsets, without moving anything to improve the match.

**Findings.** The two registered outcomes above distinguish exact pixel identity from a narrower photographic match. Their numerical calculations have been independently checked.

**Limitations.** Even a perfect photographic match does not identify a letter, prove an annotation boundary, or supply a translation.

**Next step.** If the frozen correspondence gate passes, inspect only the predefined training-page contexts and competing coordinate boxes, recording ambiguity rather than adjusting them.
''',encoding='utf8')
dump(Path('results/E547/retention_validation.json'),dict(status='pass_computation_and_independent_audit',P1=pair['P1'],P2=pair['P2'],manual_views_in_E547=0,no_semantic_translation_claim=True))
extras=[s for s in bindings if s.startswith(('src/','tests/'))]+['tools/verify_E547_qualification_entry.py','tools/verify_E547_pair_entry.py','logs/E547_guard_argument_refusal_note.json',load('results/E547/primary_source/primary_source_receipt.json')['raw_path']]
print(dict(sealed=seal('E547',report,f"E547 fixedbaseframe vsprimaryYale: {pair['P1']};{pair['P2']}. Qualifiedcontrols/independentscalar audit, zero manualviews/OCR or charactermeaning.",extras,'Frozen photographic frame comparison only; no glyph/unit/language validation',bindings)))
