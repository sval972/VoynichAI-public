from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E545_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E545_verified_source_binding.json')['bindings'],**load('data/metadata/E545_header_output_binding.json')['bindings'],**load('data/metadata/E545_selected_output_binding.json')['bindings']};verify_bindings(bindings)
for tag in ['E545_SOURCEFREE_BOUNDED_HEADER_QUALIFICATION','E545_VERIFIED_SOURCE_HEADER_INVENTORY','E545_INDEPENDENT_HEADER_ROUTE_AUDIT','E545_EXACT_TRAIN_FILE_METADATA','E545_INDEPENDENT_SELECTED_FILE_AUDIT']:check_guard(tag)
inventory=load('results/E545/v1/header_inventory.json');a=load('results/E545/v1/independent_header_route_audit.json');b=load('results/E545/v1/independent_selected_file_audit.json');assert a['status']=='pass_complete_metadata_inventory' and b['status']=='pass_exact_selected_bytes_metadata_scope';r=load('results/E545/v1/selected_file_byte_receipt.json');metadata=load('results/E545/v1/selected_file_metadata_readiness.json');header=metadata['header']
report='reports/E545_EXACT_TRAIN_FILE_METADATA_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E545 — Exact first TRAIN raster bytes and metadata

The complete bounded archive inventory has {len(inventory['headers'])} effective headers/{inventory['declared_regular_bytes']:,} declared regular-file bytes. Exactly one frozen declared route matched the preselected f1r/image210 file. Its {r['bytes']:,} bytes were copied to a separate local file without arbitrary tree extraction or image pixel decoding. Independent stream comparison confirms byte-for-byte identity/SHA256 `{r['sha256']}`. Source dimensions, orientation and format were inspected as metadata only.

P1 exact unique declared route: PASS. P2 original single-frame metadata gate: **{metadata['P2_metadata_match_candidate']}**, header status **{header['status']}**. This result is preserved without relaxing the original rule. The separately documentation-motivated E546 fixed-frame-zero policy was frozen and qualified before these native headers; it is an explicit subsequent alternative, not a retroactive regrade. Pixel/frame correspondence and annotation/unit interpretation remain unverified here.

The source-free qualification passed32fixtures. Source binding preceded archive access; each stage's outputs were frozen before audit. Header audit independently checks effective records, path safety, size/count bounds and exact route selection. Selected-file audit independently compares archive/copy bytes and, where supported, raw classic-TIFF dimension/orientation scalars. Shared Python tar/gzip primitives are disclosed; unsupported scalar-parser scope is explicit. No native text, other image payload, OCR, annotation graph/category, protected pixel, transform, GPU or Azure use. All guarded stages closed without physical storage events.

## Plain-language explanation

**Question.** Is the file we selected really the exact file named by the annotation metadata, and is its packaging compatible with our rules?

**Approach.** We checked the archive's file list, copied only the fixed training image, and compared its bytes independently before inspecting its technical headers.

**Findings.** The exact named file is now available and verified. The original technical acceptance result above remains recorded, including any refusal caused by multiple image levels.

**Limitations.** Matching a filename and dimensions does not prove where a box lands or that its contents constitute one character.

**Next step.** Apply the separately frozen fixed-base-frame rule and compare that frame with the primary Yale page before viewing the annotation crop.
''',encoding='utf8')
dump(Path('results/E545/retention_validation.json'),dict(status='pass_exact_selected_byte_integrity_original_metadata_result_preserved',P1=True,P2=metadata['P2_metadata_match_candidate'],header_status=header['status'],native_pixel_decode=False,raw_selected_file_locally_preserved_not_staged=True))
extras=[s for s in bindings if s.startswith(('src/','tests/'))]
print(dict(sealed=seal('E545',report,f"E545 exactTRAINfile{r['bytes']:,}bytes independently matches its unique declared archive route; originalsingleframe gate{header['status']}preserved. No nativepixel decode or character truth.",extras,'Bounded archive header inventory and exact TRAIN file byte/metadata scope only',bindings)))
