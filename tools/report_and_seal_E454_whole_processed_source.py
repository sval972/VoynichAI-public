from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E454_preregistration.json');f=load('data/metadata/E454_acquired_source_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E454/v1/independent_reference_audit.json');b=load('results/E454/v1/reference_binding.json');assert a['status']=='pass' and b['decoded_size']==[2412,2375];check_guard('E454_WHOLE_PROCESSED_ACQUISITION');check_guard('E454_WHOLE_PROCESSED_AUDIT')
report='reports/E454_DOCUMENTED_WHOLE_PROCESSED_SOURCE_REPORT.md'
Path(report).write_text('''# E454 — Documented whole-page processed candidate is available

T1–T3 pass: exactly one documented request returned842,441JPEG bytes, RGB2412×2375 as predicted. Original decoded-pixel hash and exact source bytes audited; no image manually viewed and no coordinates transferred. Same dimensions as the viewer do not prove identity geometry or original tracing-date binding.

Preserved HTML explicitly names [the whole-page processed asset](https://voynich-sh.netlify.app/assets/folii/f85v_86r/uv.jpg?v=5). The literal v=5query was retained from that source, not invented or swept. No redirects/auth/browser/script execution/API/table/gloss request. SHA256baa4f3a85bd1d12e04f58b2dbf38583dcbe18e463d487d2a146da437bbb41cad; RGBpixel SHA256cc79cbc8ec59420c925e687615f33e4c4d12caf519adcb1563595636cf59dddc. It is a current processed candidate, not asserted physical UV photography or a dated author-original frame.

Acquired outputs frozen before audit, exact bytes/decode/source role independently rechecked (Pillow decoder shared). Producer body1.49seconds/run guard2.93seconds/audit3.06seconds, no physical storage events. No protected/class/transcription values, source/corpus/model changes, GPU/Azure/contact/publication/reset. E447/E449/E453 failures remain unchanged.

Next: register a fixed full-image candidate→viewer geometry check using source-only inverse grayscale and unchanged qualified estimator. Verify exact identity-frame prediction separately from map acceptance. Only a checked relation could support later tracing-reference comparisons; matching dimensions/filename alone are insufficient.

## Plain-language explanation

**Question.** Is the documented processed picture of the whole foldout available?

**Approach.** We requested the one exact documented file and checked its bytes and dimensions, without inspecting text or trying to move outlines.

**Findings.** It exists and has the same dimensions as the viewer picture.

**Limitations.** Equal sizes do not establish that details occupy identical positions, or that this file created the tracing reference. Nothing has been read.

**Next step.** Test the relationship between the two whole-page pictures before using the new file for coordinates.

[Protocol](../experiments/E454_DOCUMENTED_WHOLE_PROCESSED_SOURCE_PROTOCOL.md), [source binding](../results/E454/v1/reference_binding.json), [audit](../results/E454/v1/independent_reference_audit.json).
''',encoding='utf8')
dump(Path('results/E454/retention_validation.json'),dict(status='pass_documented_whole_processed_source_only',decoded_size=b['decoded_size'],bytes=a['bytes'],manual_views=0,physical_processing_history_frame_and_units='UNKNOWN'))
extras=[q.as_posix() for q in Path('data/raw/E454_TRAIN_whole_processed').rglob('*') if q.is_file()]
print(dict(sealed=seal('E454',report,'E454 documented whole-page processed source available:842441bytes/RGB2412×2375/exact decode/hash audit pass, no views or transfer. Next frozen whole-image frame check; dated processing/unit truth unknown.',extras,'Exact current processed source availability; no shared-frame or physical UV proof',bindings)))
