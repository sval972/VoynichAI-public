from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E526_preregistration.json');f=load('data/metadata/E526_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E526/v1/independent_header_prefix_audit.json');assert a['status']=='pass';check_guard('E526_PACKAGE_SCHEMA_ONLY');check_guard('E526_HEADER_PREFIX_AUDIT');s=load('results/E526/v1/summary.json');report='reports/E526_ANNOTATION_ARCHIVE_SCHEMA_READINESS_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E526 — Annotation package schema can support a later split gate

The pinned project archive passes its published MD5 and local SHA256 checks. Its 160 member headers declare 4,807,748 regular-file bytes; all fit the registered path/type/size bounds. No member is extracted, executed or rendered. Only the small 2,324,622-byte project package is acquired, not the separate 1.9 GB image archive. Source attribution: Torsten Timm, [Archetype: Voynich Palaeography](https://zenodo.org/records/18827108), annotation/database CC BY 4.0; Yale image rights remain separate.

The selected member is `digipal_project/archetype.sql`. Before text decoding, the conservative boundary rule stops at the first COPY word, byte offset 146,752, leaving 140 CREATE TABLE names in the safe schema prefix. COPY data rows and following values are not decoded or imported. A bounded raw read can buffer bytes beyond the stop point; those bytes are not interpreted or saved as a decoded prefix. Tar/gzip operations similarly process raw package bytes for header access without decoding native pixels. This is a metadata inspection, not a universal SQL parser or an annotation-data study.

The schema exposes a possible route for gating: image records have identity/locus and width/height fields, while annotation records link through image IDs and contain geometry/rotation fields. Graph/category labels occupy separate linked structures. These field definitions do not establish populated values, correct folio identities, coordinate units, image versions or verified glyph boundaries. No primitive unit, hand, sound or language has been inferred.

Nine synthetic guards pass, including conservative false early boundaries, inline INSERT, unexpected SELECT, an exact harmless setup exception, bounds and forbidden archive names/types. Independent tar-header replay and a separately enumerated byte-boundary matcher reproduce the full inventory and prefix. Shared tar/parser libraries limit independence; byte and policy checks do not certify underlying labels. Both storage guards are clean. The network/producer takes about 29 guarded seconds and the audit about three; no GPU/Azure or long-running service.

Next qualify a COPY-text reader that decodes only permitted image-identity metadata, without decoding transcription/note fields. Reconcile each image to the immutable native folio split; unknown, conflicting or compound identities must refuse by default. Only after a separate frozen gate may TRAIN-linked geometry be decoded, and that geometry remains third-party discovery annotation rather than blind truth. Existing protected native text/images, known/reference holdouts and external E525 exposures remain unchanged. No project configuration or bundled installation instruction has run.

## Plain-language explanation

**Question.** Can we inspect the database's organization without accidentally viewing reserved manuscript examples?

**Approach.** We verified the small package, listed its files without extracting them, and stopped the database text before its first data-loading command.

**Findings.** The layout links annotations to individual images, with fields that could support a page-by-page access gate.

**Limitations.** We have not checked any actual annotation, coordinate, character label or image. A field name does not prove that its contents are accurate.

**Next step.** Verify image identities first and allow only designated training-page geometry through a separately tested reader.
''',encoding='utf8')
dump(Path('results/E526/retention_validation.json'),dict(status='pass_schema_prefix_only',archive_bytes=2324622,member_headers=160,prefix_bytes=146752,tables=140,native_annotation_rows_decoded=0,native_pixels_decoded=0,no_extraction_or_execution=True))
extra=['src/corpus/archive_schema_guard.py','tests/test_archive_schema_guard.py','data/raw/E526_annotation_package/project.tar.gz']
print(dict(sealed=seal('E526',report,'E526 pins small third-party annotation package; 160 safe headers / 140 table names from 146752-byte SQL prefix ending before first COPY. No rows, native pixels, extraction or execution; image-identity/folio gate must qualify next.',extra,'Metadata/schema-only source readiness, not native annotation truth',bindings)))
