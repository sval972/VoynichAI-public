from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for s in ['data/metadata/E561_preregistration.json','data/metadata/E561_output_freeze.json']:bindings.update(load(s)['bindings'])
verify_bindings(bindings);check_guard('E561_QUALIFIED_TECHNICAL_TEXT');check_guard('E561_INDEPENDENT_TEXT_METADATA_AUDIT');a=load('results/E561/independent_text_range_audit.json');assert a['status']=='pass_scoped_declared_text_metadata';o=load('results/E561/selected_technical_text.json');assert len(o['fields'])==4;model=[r for r in o['fields'] if r['name']=='Model'][0];assert '(0.9630 secs)' in model['text'];target=Path('data/metadata/E561_manual_technical_observation.json');assert not target.exists();dump(target,dict(UTC=datetime.now(timezone.utc).isoformat(),P1='PASS_EXPLICIT_EXPOSURE_TEXT',reason='Model field contains literal (0.9630 secs)',camera_make='MegaVision',timestamp_literal='2014:08:18 17:21:45',timestamp_not_independent_historical_verification=True,band_wavelength_filter_identity='UNKNOWN_FROM_SELECTED_FIELDS',copyright_field='Seven spaces then terminal NUL, not a license grant',no_native_pixel_feature_adoption=True))
report='reports/E561_RAW_OPTICAL_TECHNICAL_TEXT_METADATA_REPORT.md';assert not Path(report).exists();Path(report).write_text('''# E561 — Exposure metadata is present; band meaning remains unresolved

Four permitted fields are present in the saved raw TIFF prefix: Make, Model, DateTime and Copyright. P1 passes narrowly because Model explicitly includes `(0.9630 secs)`, beyond the filename. Make is MegaVision; the timestamp literal is2014:08:18 17:21:45. These are technical source strings, not independently verified historical facts. The selected fields do not resolve wavelength/filter identity or calibrate brightness across images. No ImageDescription or XMP field appears among these selected first-directory tags; no broader metadata-absence claim follows.

The copyright field contains seven spaces and a terminal NUL. It is not a license grant. The collection's imaging credit from E560 remains necessary documentation for future use. No code, XML or metadata instruction ran. No network request, figure, other directory or native pixel was opened.

Ten source-free fixtures pass. Exact entries, offsets and bytes are retained with a separate UTF8 text view that removes only terminal NULs. Every admitted text range ends before the declared pixel strip. Output was frozen before independent integer-directory/range/hex/UTF8 checks; all four fields agree. Physical disk guards are clean. The selected single-file scope cannot establish common exposure, registration, independence or physical interpretation of other bands.

## Plain-language explanation

**Question.** Does the raw image carry technical information that helps us interpret it?

**Approach.** We read only a few declared text fields from the already saved header, preserving their original bytes.

**Findings.** The file records camera information, a timestamp and an exposure of0.9630seconds. That helps document the source, but does not fully explain the lighting code in its filename.

**Limitations.** Different exposure times or processing can change brightness. A bright or dark mark across two images is not automatically a different physical ink. No image pixels have been studied here.

**Next step.** Acquire this one fixed raw image with bounded, preserved checkpoints, then check its geometry against our existing training-page scan. Broader band comparisons need their own source checks and frozen predictions.
''',encoding='utf8');dump(Path('results/E561/retention_validation.json'),dict(status='pass_scoped_technical_text',P1='PASS_EXPLICIT_EXPOSURE_TEXT',fields=4,no_band_calibration_or_native_pixel_claim=True));extras=['src/imaging/bounded_tiff_text_fields.py','tests/test_bounded_tiff_text_fields.py'];print(dict(sealed=seal('E561',report,'E561 four literal technical TIFF fields audited; P1 passes narrowly for0.9630-second exposure. Band/filter meaning and calibration remain unknown, no network/pixels/XML execution.',extras,'Bounded technical metadata from an already saved TRAIN image prefix',bindings)))
