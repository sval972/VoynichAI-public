from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E444_preregistration.json');f=load('data/metadata/E444_acquired_source_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E444/v1/independent_reference_audit.json');assert a['status']=='pass' and a['T2']=='PASS_AVAILABLE_EXPECTED_DIMENSIONS';check_guard('E444_REFERENCE_ACQUISITION');check_guard('E444_REFERENCE_AUDIT')
report='reports/E444_DOCUMENTED_REFERENCE_TILE_SOURCE_REPORT.md';Path(report).write_text('''# E444 — Processed tracing-reference candidate available

T1–T3 pass within source availability/decoding scope. The single documented region-1 tile request returned a537,747-byte RGB JPEG at3600×3551, matching the tracing file's imageWH. No manual view, image fit or annotation correction occurred. Matching dimensions make this a useful reference candidate; they do not prove its dated-source identity or physical letter accuracy.

The URL is literal substitution into the already preserved viewer tile template: `https://voynich-sh.netlify.app/assets/paragraphs/f85v_86r/P1_uv.jpg`. One ordinary public GET, zero redirects, no retry/API substitution/authentication/browser or external execution. The entire physical group f85_f86/fRos is TRAIN. Existing native witnesses/tokenization/roles and protected boundaries unchanged.

Preserved source SHA256 `e2ce4f8a0b3aa42488ea3810f7829e7e8b7db5f8d1fff468ef0996639456ee87`; decoded RGB pixel-byte SHA256 `a7c3e8b380d05b81e546c51f0a9f02cc665687ac8851e645490d472c293e8c73`. Acquired outputs bound before independent byte/role/dimension/pixel-hash audit. Pillow decoding shared; no independent image-history or ultraviolet measurement claim. The reference is author-processed imagery and must not replace the institutional source.

Observation: a reference candidate with the exact declared coordinate dimensions is now preserved. Inference: a separately registered direct comparison of the same fixed raw trace with this tile may distinguish a tracing-reference match from the published crop-to-folio mapping problem. UNKNOWN: which source/version the tile represents, exact original institution relation, processing history and physical unit interpretation. E443's mark-on-decoration observation remains unchanged.

Producer body1.46seconds; acquisition/audit guards3.09/3.02seconds, no physical storage events. No protected value, new transcription/class/meaning, model update, glyph label, GPU, Azure, contact, publication or reset. Next register at most two views of a mechanical raw-coordinate crop around the same ID1 outline, then separately qualify any photometric/partial-frame image matching before another institutional transfer.

## Plain-language explanation

**Question.** Is the picture used as a tracing reference publicly available?

**Approach.** We requested one exact path already named by the viewer and checked its file and dimensions.

**Findings.** The processed picture is available and has the dimensions recorded in the tracing file. Its original downloaded bytes are saved.

**Limitations.** We have not inspected it or proved that it is the exact picture used when the annotation was made. Its processed appearance is not evidence of a physical ultraviolet scan. No letter or reading has been established.

**Next step.** Check the same fixed outline directly in this reference picture. That may explain why the published coordinates place it over decoration in the institutional picture.

[Protocol](../experiments/E444_DOCUMENTED_REFERENCE_TILE_AVAILABILITY_PROTOCOL.md), [source binding](../results/E444/v1/reference_binding.json), [independent audit](../results/E444/v1/independent_reference_audit.json), [original processed candidate](../data/raw/E444_TRAIN_reference/P1_uv_reference.jpg).
''',encoding='utf8')
dump(Path('results/E444/retention_validation.json'),dict(status='pass_processed_reference_candidate_only',T1=a['T1'],T2=a['T2'],T3=a['T3'],requests=1,bytes=537747,decoded_size=[3600,3551],views=0,physical_UV_glyph_and_source_history='UNKNOWN'))
extras=[q.as_posix() for q in Path('data/raw/E444_TRAIN_reference').rglob('*') if q.is_file()];note='E444 one documented processed reference tile available:537,747bytes/RGB3600×3551 matches trace imageWH, source/decoded-pixel audit passes. No views/fit/unit adoption; processing/date/source history unknown. Next same fixed raw-coordinate ID1 reference view, then separately qualified partial-frame/photometric matching if needed.'
print(dict(sealed=seal('E444',report,note,extras,'Processed reference candidate availability and decoding only; physical/source-frame identity unqualified',bindings)))
