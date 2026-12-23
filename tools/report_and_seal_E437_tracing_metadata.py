from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E437_preregistration.json');f=load('data/metadata/E437_completed_acquisition_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
a=load('results/E437/v1/independent_structure_audit.json');b=load('results/E437/v1/independent_acquisition_audit.json');assert a['status']==b['status']=='pass';assert a['M2']=='UNKNOWN_SCHEMA_PREDICTION';check_guard('E437_TRACING_METADATA');check_guard('E437_TRACING_METADATA_AUDIT')
report='reports/E437_PINNED_TRAIN_TRACING_METADATA_REPORT.md';Path(report).write_text('''# E437 — Exact tracing files acquired; region-column prediction unsupported

M1 and M3 pass. M2 is UNKNOWN_SCHEMA_PREDICTION: the acquisition matches both advertised source objects, but the frozen column-name convention could not identify the transform table's region column. This is a parser/schema limitation, not evidence that the source lacks region 1 or that a manuscript hypothesis is false. No image view, coordinate fitting or physical unit adoption occurred.

Two fixed requests acquired 45,578 bytes at source commit 7580dafa624cf23a63665f4819022003f8d128ef. Each file matches its advertised byte length, Git blob SHA1 and separately recorded SHA256; zero redirects. Six existing hash fixtures pass. Acquired outputs were bound before the independent source audit, which reconstructed Git object hashes. A separate stack-based structural audit reproduces all 49 schema paths and checks CSV rows independently of the producer's recursive traversal/DictReader.

Our structural observations: the region file has exact integer paraNum 1, 19 gallows entries, 28 freeVecs entries and 47 tokenVecs entries. Candidate sign records contain polygon coordinates, a word vector and other coordinate fields alongside author transcription/classification metadata. These counts describe annotation objects and do not establish physical sign counts. The transform CSV has 44 rows and columns paragraph, origin_x, origin_y, scale, offset_dx, offset_dy and role. No transcription, class/attribute or semantic string values were emitted or used as linguistic features.

The preregistered region-ID recognizer allowed id/pid/p/region/region_id/poly/poly_id/para/paranum; it did not include paragraph. Consequently its identified region-1 row count is zero under that convention, not an observation that zero such rows exist in the source. The original inventory and gate remain unchanged. A separate experiment may qualify the actual paragraph column and coordinate equation before using numerical values or producing a view.

Original scan/crop binding, coordinate-to-ink agreement, transcription correspondence, physical units and independent annotator agreement remain UNKNOWN. Existing native witnesses, tokenization and role ledger are unchanged; the complete Rosettes group is TRAIN. No protected image/text, known-script evaluation value, new image request/view, model update, GPU, Azure, contact, publishing or reset. Producer body 0.68 seconds; acquisition/audit guards 2.94/2.92 seconds, no physical storage events.

Next: register exact CSV parsing and coordinate-map qualification, then test a deterministically selected trace against original image pixels without adjusting transforms after seeing the result. The image/annotation pairing remains a candidate, not ground truth.

## Plain-language explanation

**Question.** What information do the published tracing files actually contain?

**Approach.** We downloaded two fixed files, verified their exact versions and inspected their field names and types without using their proposed readings.

**Findings.** They include candidate sign outlines, word directions and a coordinate-transform table. The files are preserved locally and match the advertised versions.

**Limitations.** Our fixed parser did not recognize the table's region-column name. More importantly, having an outline in a file does not prove it accurately follows a letter in the picture. No translation follows from these records.

**Next step.** Qualify the table parser and geometry calculation, then check a fixed outline against the original picture while retaining any disagreement.

[Protocol](../experiments/E437_PINNED_TRAIN_TRACING_METADATA_PROTOCOL.md), [structural inventory](../results/E437/v1/structural_inventory.json), [source audit](../results/E437/v1/independent_acquisition_audit.json), [structural audit](../results/E437/v1/independent_structure_audit.json).
''',encoding='utf8')
dump(Path('results/E437/retention_validation.json'),dict(status='pass_sources_with_schema_prediction_unknown',M1=a['M1'],M2=a['M2'],M3=a['M3'],requests=2,bytes=45578,views=0,physical_trace_and_glyph_truth='UNKNOWN',original_column_convention_preserved=True))
extras=[q.as_posix() for q in Path('data/raw/E437_tracing_metadata').rglob('*') if q.is_file()]+['tests/test_E433_git_blob.py']
note='E437 exact two TRAIN tracing/transform objects acquired (45,578 bytes); six fixtures and independent hashes/49-path schema audit pass. 19 candidate sign polygons/47 word vectors are annotations, not physical letter counts. Frozen ID parser excludes actual paragraph column: M2 unknown preserved; next separately qualify actual coordinate parsing and trace alignment.'
print(dict(sealed=seal('E437',report,note,extras,'Pinned native TRAIN annotation metadata; schema prediction unsupported, no physical or linguistic adoption',bindings)))
