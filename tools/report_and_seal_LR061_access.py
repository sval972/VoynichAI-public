from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/LR061_preregistration.json');bindings=dict(p['bindings'])
for path in ['data/metadata/LR061_metadata_request_binding.json','data/metadata/LR061_summary_recovery_binding.json','data/metadata/LR061_observation_freeze.json']:bindings.update(load(path)['bindings'])
verify_bindings(bindings);check_guard('LR061_INDEPENDENT_ACCESS_METADATA_AUDIT');a=load('results/LR061/independent_access_metadata_audit.json');assert a['status']=='pass_scoped_access_and_metadata';obs=load('data/metadata/LR061_access_observations.json');labels=obs['MSI_directory_labels'];assert len(labels)==4;correction=Path('data/metadata/LR061_wording_scope_correction.json');assert not correction.exists();dump(correction,dict(utc=datetime.now(timezone.utc).isoformat(),original_note='The frozen paraphrase called one folder calibrated-color TIFFs',corrected_scope='True-color TIFF is a folder/documentation label; actual calibration was not verified in this metadata-only review',original_observation_and_freeze_unchanged=True,no_new_source_claim_or_network_request=True));report='reports/LR061_ORIGINAL_DATA_ACCESS_AND_MSI_LEAD_REPORT.md';assert not Path(report).exists();table='\n'.join('- `'+name+'`' for name in labels)
Path(report).write_text(f'''# LR061 — Original annotation access remains unresolved; an optical-image lead is documented

No richer original-author annotation release was admitted from this bounded review. The inspected [institutional signposting linkset](https://repository.upenn.edu/signposting/linksets/5db6a3b2-e18d-4cf7-bfd4-ba8c0c347597/json) has one item link, to the already known article PDF. It does not advertise an annotation dump among those items. That is a statement about the inspected metadata, not proof of global absence. The original paper's 2020 private-implementation statement does not establish current availability. Forum search leads were not adopted as verified access evidence.

A different source lead is worth checking. In her [September 2024 announcement](https://manuscriptroadtrip.wordpress.com/category/voynich-manuscript/), Davis describes a public release of multispectral images captured in 2014, names four folder types, requests imaging-project credit, and cautions that processed colors need careful interpretation. This is an attributed imaging release, not primitive-character annotation data. The author-linked [public directory](https://drive.google.com/drive/folders/1mNQGKQDSCR4M_c2M2JrsU5soghvYwMig?usp=sharing) returns HTML with these four accessibility labels:

{table}

The `Shared folder` suffix is interface text, retained here to show the raw labels. These labels establish accessible directory metadata. They do not establish child-file identity, dimensions, calibration, alignment with our current scans, scientific usefulness, or image-use terms. No child image, PDF, archive or native annotation payload was downloaded. A frozen note's phrase “calibrated-color” has a separate scope correction: true-color is the documented label; actual calibration has not been checked. The original note and its freeze remain preserved.

The review closes at two queries, four page/metadata opens, two finds and two ordinary logical metadata retrievals. Web-reader limitations on the institutional and Drive routes were preserved. The ordinary requests returned HTTP200 with 1,595-byte JSON and 345,691-byte HTML bodies, within the 1 MiB limits, using verified TLS and exact public redirect allowlists. No login, contact, payment or access-control bypass. Same-resource redirects were allowed explicitly; no source request was repeated for recovery.

Both requests completed before a local summary write failed because its output directory was missing. The original code, receipts, traceback and clean physical-disk guard remain. Only the aggregate JSON was reconstructed from saved receipts, without new network calls. This was a software directory error, not a Disk154/NTFS140 event.

Four metadata-parser fixtures pass. After observations and the request ledger were frozen, an independent audit checked request counts, sizes, hashes, linkset items and raw HTML folder labels without importing the production label parser. JSON and HTML entity-unescape primitives are shared. Source-derived paraphrases remain under180words per page. Documentary folio mentions and unlocated examples are logged; no native corpus values, shape/sound assumptions, hand assignment or language feature was adopted. Existing splits and earlier physical failures remain unchanged.

## Plain-language explanation

**Question.** Can we obtain better independent information about the marks, beyond the boxes and category names already checked?

**Approach.** We used a small, fixed search budget on primary sources and inspected only public metadata.

**Findings.** We did not confirm a richer original annotation database. We did confirm that the author-linked multispectral directory exposes four folder labels. Different imaging bands might help with faded marks, but their actual files have not been inspected.

**Limitations.** A directory listing is not validated image data, and optical images still do not supply character meanings. The bounded search does not prove that other annotation data is unavailable.

**Next step.** Separately inventory the optical collection's file metadata and identify only an exact permitted training-page source, initially f1r. Check size, provenance, format and frame requirements before downloading or interpreting any image. Notify the user before any substantial machine-bound transfer.
''',encoding='utf8')
dump(Path('results/LR061/retention_validation.json'),dict(status='pass_bounded_primary_metadata_review',original_annotation_release_admitted=False,global_absence_not_claimed=True,MSI_lead='Author link and four directory labels only',source_payloads_acquired=False,queries=2,opens=4,finds=2,ordinary_logical_metadata_retrievals=2,missing_summary_directory_failure_and_receipt_recovery_preserved=True,wording_scope_correction_preserved=True,no_new_native_pixel_or_word_features=True))
extras=[s.as_posix() for s in Path('literature/raw/LR061').rglob('*') if s.is_file()];print(dict(sealed=seal('LR061',report,'LR061 bounded primary review admits no richer original annotation release; confirms author-linked MSI directory metadata/four labels only. No native payload, global absence or calibration claim; summary-directory failure recovered from saved receipts.',extras,'Bounded public metadata access and an unadmitted optical-source lead, not original part-label or manuscript-image validation',bindings)))
