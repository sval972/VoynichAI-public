from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for path in ['data/metadata/E557_preregistration.json','data/metadata/E557_v2_binding.json','data/metadata/E557_request_binding.json','data/metadata/E557_observation_freeze.json']:bindings.update(load(path)['bindings'])
verify_bindings(bindings);check_guard('E557_V2_QUALIFIED_ROOT_ID_ASSOCIATION');check_guard('E557_FOUR_METADATA_LISTINGS');check_guard('E557_INDEPENDENT_DIRECTORY_METADATA_AUDIT');audit=load('results/E557/independent_metadata_audit.json');assert audit['status']=='pass_scoped_metadata_audit';obs=load('results/E557/observed_child_metadata.json');assert len(obs['f1r_metadata_candidates'])==2
report='reports/E557_MSI_DIRECTORY_METADATA_INVENTORY_REPORT.md';assert not Path(report).exists();Path(report).write_text('''# E557 — Two f1r optical-directory candidates, no image admission

The four fixed [author-linked public subdirectories](https://drive.google.com/drive/folders/1mNQGKQDSCR4M_c2M2JrsU5soghvYwMig) yielded 32 observed document rows. Two are unambiguous filename-metadata candidates for the already designated TRAIN page f1r: `Voynich_001r` under processed images and raw TIFFs. Both are folders, not admitted image files. P1 passes for four distinct root-folder IDs; P2 passes for a metadata candidate only. The six observed rows in each color folder refer to other pages; their omission of f1r is not proof of absence in partial listings.

The initial reader passed eight synthetic fixtures but refused all five real root rows: dates and sizes share the filename styling. The root also contains a README PDF in addition to the four folders. Original code, refusal, tests and clean guard remain. A separate v2 amendment, frozen before child requests, restricts name nodes to the explicit filename column and distinguishes folder rows from total rows. Its ten fixtures pass. All five root rows are retained; only the original four folders were requested. The README was not opened.

Exactly four ordinary verified-TLS HTML retrievals completed, each under the 4 MiB bound, with no retry, preview, thumbnail, script execution or deeper traversal. All raw HTML, headers, receipts and hashes remain. Display-name text includes accessibility suffixes such as `Shared`; original strings and raw tags remain alongside the explicit case/prefix/zero-padding folio view. We did not silently rename files.

The output was frozen before a separate element-tree audit checked five root rows, 32 child rows, exact IDs/names, folio derivations, request scope, byte counts and hashes. The audit shares Python's HTML tokenization and entity decoding but does not import the production association logic. All physical disk guards are clean. Protected page names were encountered only as directory metadata; no native payload or new glyph/text feature was opened. File dimensions, exact byte sizes, format, bands, alignment and calibration remain unverified. Folder labels alone establish none of these.

## Plain-language explanation

**Question.** Does the multispectral collection contain a usable route to a page we are allowed to study?

**Approach.** We inspected four file listings and checked that each name was connected to its own file ID. We downloaded no manuscript images.

**Findings.** Two folders are labeled as page f1r. One is described as processed images and the other as raw TIFFs. This is a concrete source lead.

**Limitations.** A label does not prove what an image contains or whether it can reveal faint ink. We also cannot claim that these listings show every file.

**Next step.** Inspect only the two f1r subfolder listings, freeze a candidate file and check its source metadata and image-header requirements before opening pixels. Different light bands could help test faint-connector explanations, but they cannot by themselves identify a language or translate a mark.
''',encoding='utf8')
dump(Path('results/E557/retention_validation.json'),dict(status='pass_scoped_directory_inventory',P1='PASS_FOUR_DISTINCT_FOLDER_IDS',P2=obs['P2'],observed_document_rows=32,f1r_folder_candidates=2,original_root_reader_refusal_preserved=True,no_native_payload=True,no_completeness_or_calibration_claim=True))
extras=['src/corpus/public_drive_metadata_rows.py','tests/test_public_drive_metadata_rows.py','src/corpus/public_drive_metadata_rows_v2.py','tests/test_public_drive_metadata_rows_v2.py']+[s.as_posix() for s in Path('literature/raw/E557').rglob('*') if s.is_file()]
print(dict(sealed=seal('E557',report,'E557 metadata inventory finds two f1r folder candidates among 32 observed child rows; P1/P2 pass only for directory identity. V1 schema refusal preserved, v2 qualified and independent audit pass; no image payload or completeness claim.',extras,'Public directory identity and training-page source candidates only',bindings)))
