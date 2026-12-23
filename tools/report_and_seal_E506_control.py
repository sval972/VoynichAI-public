from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E506_preregistration.json');f=load('data/metadata/E506_pixel_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);assert load('results/E506/v1/independent_source_pixel_audit.json')['status']=='pass';check_guard('E506_EUROPEAN_CONTROL_PIXEL_AUDIT')
dump(Path('results/E506/v1/manual_whole_line_observation.json'),dict(observed_utc=datetime.now(timezone.utc).isoformat(),view_path='results/E506/v1/known_train_row2.png',tool='view_image',detail='original',manual_views=1,tool_resize_notice=False,primed_observer=True,coarse_only=True,P1='SUPPORTED_PRIMARY_WRITING_VISIBLE',P2='SUPPORTED_RECURRENT_SHORT_UPPER_HORIZONTAL_STROKES',P3='UNKNOWN_CHARACTER_WORD_BOUNDARIES_AND_ABBREVIATION_ROLES',additional_observation='Irregular black regions surround the retained line; they must not be automatically counted as writing ink',script_language_origin_not_inferred=True,new_native_views=0))
report='reports/E506_EUROPEAN_UPPER_STROKE_CONTROL_REPORT.md';Path(report).write_text('''# E506 — Upper strokes also visible in the fixed European handwriting control

The first eligible known TRAIN row supplies a useful physical negative-control example for H012. Whole image shows primary writing and recurrent short upper horizontal strokes (P1/P2 supported). Their exact character attachment, word-spanning role and abbreviation interpretation remain UNKNOWN (P3), because no independent character coordinates exist. Dataset transcription contains marks, but it is not projected onto guessed pixel spans. One primed observer, no blinded paleographic replication. No new Voynich or historical Indic view, script classifier, phonetic key or translation.

Exactly one fixed whole-line view at original detail, no reported tool resizing, cropping, contrast or search for a favorable word. Source row2 is immutable E402 TRAIN, originally selected without handwriting exposure; protected Parquet rows not opened. Metadata labels preserve Paris BnF esp.480 and filename L-Cas/C-13/S-Sem. These are dataset labels, not our independent date/script certification. One source manuscript, not independent writer samples. Earlier historical three whole views unchanged; H012 remains untested as a native joining mechanism.

Original PNG payload copied byte-identically under a displayable filename, not a replaced source. Independent OpenCV/Pillow exact check of all832,822RGB pixels; possible shared PNG backend disclosed. This qualifies source transfer, not historical interpretation. Storage guard clean. No download, training, cloud or source normalization.

An additional visible issue matters for feature design: irregular black regions surround the retained line. A dark-pixel horizontal-run statistic could measure this exterior rather than the writing. Do not silently remove it as certified background or compare raw whole-image run lengths across unmatched pages and line contexts. Next quantify this contamination under an explicitly conditional masking hypothesis and adversarial ink-touching-edge controls, then define a composition feature requiring independent body/attachment geometry. Mere upper strokes are not a script/language identifier. This observation is a negative-control readiness result, not a refutation of all Indic connections.

## Plain-language explanation

**Question.** Do upper horizontal strokes also occur in the European handwriting we already have?

**Approach.** We inspected the first permitted training line, without selecting a promising word or changing the image.

**Findings.** Several upper strokes are visible. The image also has dark areas outside the writing that could mislead a simple detector.

**Limitations.** We cannot yet reliably say which letters a stroke joins or whether it marks an abbreviation. Similar strokes do not show a shared language or origin.

**Next step.** Check how image borders affect measurements, then compare specific joining behavior with controls rather than comparing appearance alone.
''',encoding='utf8')
dump(Path('results/E506/retention_validation.json'),dict(status='pass_control_source_readiness',manual_known_views=1,new_native_views=0,pixels_checked=832822,H012_not_tested=True))
print(dict(sealed=seal('E506',report,'E506 fixed first-knownTRAIN wholeline has upper strokes/black exterior;one primed view,832822pixels audited. H012comparison untested, no native views.',[],'Known-source visual control readiness, not native script classification',bindings)))
