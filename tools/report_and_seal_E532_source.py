from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E532_preregistration_v3.json');f=load('data/metadata/E532_output_binding_v3.json');bindings={**p['bindings'],**load('data/metadata/E532_final_audit_code_binding_v3.json')['bindings'],**f['bindings']};verify_bindings(bindings);check_guard(f['completed_source_guard']);check_guard('E532_INDEPENDENT_COMPLETE_SOURCE_V3_AUDIT')
audit=load('results/E532/v3/independent_chunk_full_source_audit.json');assert audit['status']=='pass';m=load('results/E532/v3/ready_source_manifest.json');assert m['status']=='VERIFIED_COMPRESSED_SOURCE_ONLY'
report='reports/E532_VERIFIED_COMPLETE_IMAGE_SOURCE_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E532 — Complete compressed image source verified

The complete {m['bytes']:,}-byte compressed source is locally preserved. All {len(m['chunks']):,} ordered ranges cover the published size without holes or overlap. Independent streaming replay confirms every range receipt/hash, the assembled file, the published MD5 `{m['md5']}`, full SHA256 `{m['sha256']}`, and the earlier first-megabyte probe. This establishes exact source-byte acquisition, not image content, folio, annotation or character correctness.

Initial four-megabyte requests, later one-megabyte sequential requests, and the separately qualified two-request pipeline retain their original versions, failures, partials and receipts. Short responses, transport timeouts and TLS failures were not treated as disk errors or silently accepted. Out-of-order complete ranges survived retry/resume. The v3 pipeline inherited224verified ranges/448,790,528bytes; its29scientific fixtures and8production-driver synthetic failure/resume cases passed before acquisition. Supervision stayed in the same guarded process, bounded to two network requests and four-hour phases. Clean final source/audit guards have no physical storage events.

The [published Zenodo source](https://zenodo.org/records/18827108) and its immutable source metadata remain pinned. E542's alternate published route matched sampled bytes but failed the speed prediction; the acquisition URL was unchanged. Raw chunks, failed partials and the assembled archive stay local and Git-ignored, with metadata/hash references committed. No source-version replacement, source normalization, archive extraction, native pixel decoding, new text features, protected-text exposure, GPU or Azure resource was part of this acquisition experiment. Downloading the opaque archive does not authorize opening protected image/text contents.

The independent auditor imports no acquisition planner, reconciler or response validator; it directly checks saved range arithmetic, headers and streamed bytes with standard hashing primitives. Source checksum agreement is an integrity result, not independent provenance/rights verification. Rights of manuscript images remain distinct from annotation licensing.

## Plain-language explanation

**Question.** Can we obtain the exact image bundle without losing or changing data during a slow, unreliable transfer?

**Approach.** We saved small pieces with receipts, resumed after interruptions, then independently checked the complete file against its published checksum.

**Findings.** The complete file now matches. Earlier failed downloads remain recorded, so the successful result can be traced and checked.

**Limitations.** A correct download does not tell us whether an annotation covers a letter, which page an image shows, or what the writing means.

**Next step.** Run the separately frozen archive-header and exact first-training-file checks, then compare its image frame with the primary Yale scan before inspecting character geometry.
''',encoding='utf8')
dump(Path('results/E532/retention_validation.json'),dict(status='pass_complete_compressed_source',bytes=m['bytes'],chunks=len(m['chunks']),md5=m['md5'],sha256=m['sha256'],source_native_pixels_decoded_by_E532=0,raw_binaries_preserved_locally_not_staged=True,failed_attempts_preserved=True))
extras=[s for s in bindings if s.startswith(('src/','tests/'))]
print(dict(sealed=seal('E532',report,f"E532 complete{m['bytes']:,}byte compressed source independently verified across{len(m['chunks'])}ranges, publishedMD5/SHA256/fullassembly/probe agree. Failures preserved, no archive/nativepixels in acquisition experiment.",extras,'Complete raw compressed-source integrity only; no native image or semantic validation',bindings)))
