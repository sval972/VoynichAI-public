from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/LR060_preregistration.json');f=load('data/metadata/LR060_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);assert load('results/LR060/independent_metadata_audit.json')['status']=='pass';check_guard('LR060_PALEOGRAPHY_METADATA');check_guard('LR060_METADATA_IDENTITY_AUDIT');report='reports/LR060_PUBLIC_PALEOGRAPHY_METADATA_READINESS_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# LR060 — A public third-party annotation source is identified, not yet admitted

A public Torsten Timm dataset provides a possible route to physical annotation geometry. It is not established as a release of Davis's original working database. The author record attributes 203 images, 1,684 graphs and five category labels; these are publisher metadata counts, not independently checked project observations. [Primary record](https://zenodo.org/records/18827108).

The README lists eight section/hand entries mapped to five scribe labels, not eight demonstrated writers. It specifies PostgreSQL/Archetype storage, a project archive and a separate image archive. Annotation/database terms are CC BY 4.0; Yale manuscript-image terms remain separate. It also lists generated crops/media and executable configuration among project contents. [Author README](https://zenodo.org/records/18827108/files/README.md).

The record's file manifest pins a 2,324,622-byte project archive and a 1,900,695,910-byte image archive by published MD5. Neither archive was acquired. The checked README is 5,857 bytes, published MD5 ffd4b907ed288f4a90d6db081a213721 and local SHA256 ca3b016fa251971945cd78833339d85c2549debb22bdfd2c224e7dd41ee73af3. The API JSON is preserved separately with exact headers/SHA256. Two registered ordinary GETs succeed without redirects. The independent audit reproduces response, file-identity, byte-size and checksum checks; storage guards are clean.

## Research inference and limits

Coordinates and repeated-form selections could help locate source material for physical character tests, but this remains a readiness lead. A graph category is not automatically one primitive character, a sound, an allograph equivalence or a correct boundary. Section-derived labels cannot be treated as independent evidence for a number of scribes. Neither the critique nor the dataset supplies a decipherment or an automatic resolution of disputed attributions.

No image, annotation rows, Docker environment, installation command or configuration was opened or executed. No new native/protected value or geometry entered analysis. Initial discovery used two searches and one metadata page before registration, explicitly disclosed; subsequent acquisition was restricted to record JSON and README. Forum snippets and unrelated search claims are not research evidence here. The public availability of this third-party source does not establish present availability or absence of Davis's original database. Current schema, coordinate frames, folio identities, annotation selection and inherited image versions remain unverified.

Next register a safe archive-member and schema-only inspection: verify the small project archive, inventory headers without extracting media or executing scripts, and stop SQL inspection before any COPY/INSERT row data. Establish a schema-driven folio/split gate before later native row access. The 1.9 GB image bundle is unnecessary until a specific source-frame need is demonstrated; existing permitted Yale TRAIN sources may be usable only after verified correspondence. Mixed-folio archives and published examples cannot silently become fresh validation or blind truth. All prior reader failures, H012 geometry limits, and the hard dictionary-key ambiguity remain unchanged.

## Plain-language explanation

**Question.** Is there public annotation data that might help us identify the physical marks we are trying to decode?

**Approach.** We checked the publisher's file list and documentation, without opening manuscript pictures or annotation records.

**Findings.** There is a small third-party project that may contain useful locations of marks. Its section labels are interpretations, not proven writers or character readings.

**Limitations.** We have not checked its coordinates, selections or boundaries. It spans the manuscript, including pages reserved from our analysis, and the image rights differ from the annotation rights.

**Next step.** Inspect only the file structure and database layout, then build a gate that permits existing training material while keeping protected pages closed.
''',encoding='utf8')
dump(Path('results/LR060/retention_validation.json'),dict(status='pass_metadata_lead_schema_not_ready',metadata_responses=2,archives_opened=0,native_values_opened=0,not_Davis_original_database=True,annotation_ground_truth_unestablished=True))
extra=[s.as_posix() for s in Path('literature/raw/LR060').rglob('*') if s.is_file()]
print(dict(sealed=seal('LR060',report,'LR060 identifies public third-party Timm Archetype metadata, not Davis original or native ground truth. Two metadata responses checked; eight section entries map to five labels, annotation/image rights distinct. No archives, annotation rows or native pixels opened; schema/split gate required.',extra,'Primary metadata readiness only; no native annotation or image analysis',bindings)))
