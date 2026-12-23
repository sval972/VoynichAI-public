from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E527_preregistration_v2.json');f=load('data/metadata/E527_output_binding_v2.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);assert load('results/E527/v2/independent_projection_gate_audit.json')['status']=='pass';check_guard('E527_IMAGE_METADATA_GATE_V2');check_guard('E527_METADATA_GATE_V2_AUDIT');failed=load('logs/storage_resume_2026_10_03/E527_IMAGE_METADATA_GATE_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and failed['stop_reason'] is None;report='reports/E527_IMAGE_METADATA_SPLIT_GATE_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E527 — Metadata gate preserves protected and conflicting image identities

The successful v2 application projects 203 image identity records, decoding only nine registered metadata fields. The exact immutable split lookup gives 77 TRAIN_METADATA_CANDIDATE, 104 PROTECTED_METADATA_ONLY and 22 NOT_READY_METADATA records. Sixteen refusals have conflicting identity fields; six have unknown/ambiguous page identities. All original metadata and refusals remain; no alias, case/whitespace repair, compound splitting or folio inference is used to increase coverage. These are availability/identity metadata counts, not native glyph/text statistics or verified image frames.

The original v1 failure is preserved: fourteen source-free fixtures pass, then the reader refuses a legal non-target COPY header containing quoted column `default` in digipal_allograph, SQL line6713. No image-identity rows had yet been reached. This is restricted-parser coverage failure, not source corruption or a physical disk error. A separately registered outcome-informed v2 changes only non-target header skipping; its columns and rows remain uninterpreted byte framing. The target header, field allowlist, escape semantics, limits and identity rules are unchanged. Quoted target columns/unsupported formats still refuse. Seventeen fixtures pass on v2, including poison invalid UTF-8 that proves excluded fields/tables are not decoded.

The reader follows a restricted form of PostgreSQL COPY text: tab columns, null detection before escape handling, declared escapes and explicit terminators. It does not execute/import SQL or claim full PostgreSQL compatibility. [Official version9.5 COPY documentation](https://www.postgresql.org/docs/9.5/sql-copy.html). Version9.6 was initially consulted, then the dump's actual9.5 documentation checked before implementation. Both source projection and an independent regex/escape-replacement replay agree on every projected field, source line and split status. Native transcription, captions, notes, graph/category labels, annotation geometry and pixels remain undecoded. Raw archive preserved; no database service, GPU, Azure or new source download.

TRAIN status here means only that explicit source identity metadata agrees with an existing permitted training page and has positive declared dimensions. It does not verify image bytes, source versions, coordinate origins, rotations, annotation boundaries, glyph identities, scribes, sounds or meaning. Protected and refused image IDs must remain excluded before geometry decoding. Public annotation selection is third-party discovery and cannot become blind ground truth or fresh confirmation.

The v1 guard records return1 with no storage events; both v2 guards close cleanly in about three seconds each. All failed and successful versions, prerequisites, logs and source metadata remain immutable. The next registered step is a selector-first TRAIN-only geometry projection, with source-free poison controls demonstrating that non-TRAIN geometry is never decoded, followed by explicit coordinate/frame qualification before any image crop or comparison. The 1.9GB image bundle remains unopened. External E525 exposure and all previous native/reference holdouts remain as documented.

## Plain-language explanation

**Question.** Can the annotation database be restricted to our allowed training pages before we inspect marks?

**Approach.** We read only page identity and image-size fields and required them to agree with the existing split. Conflicts and unknown names stay excluded.

**Findings.** Seventy-seven image records are possible training sources. Another104 remain protected, and22 have identities we cannot safely reconcile. A quoted database header initially stopped the reader; a separately tested narrow revision handles it without opening extra fields.

**Limitations.** Matching a page label does not prove that its image or coordinates are correct, or that an annotated shape is one character.

**Next step.** Check training-only annotation geometry with an access gate before decoding its values, then verify image frames.
''',encoding='utf8')
dump(Path('results/E527/retention_validation.json'),dict(status='pass_metadata_gate_v2_v1_failure_preserved',records=203,TRAIN_candidates=77,protected_metadata=104,refused_metadata=22,original_fixtures=14,v2_fixtures=17,native_geometry_text_pixels=0,not_frame_or_label_truth=True))
extra=['src/corpus/copy_text_projection.py','src/corpus/copy_text_projection_v2.py','src/corpus/annotation_folio_gate.py','tests/test_copy_projection_and_gate.py','tests/test_copy_projection_and_gate_v2.py']
print(dict(sealed=seal('E527',report,'E527 retains quoted non-target-header v1 refusal; v2 narrow skip change qualifies17fixtures and203 metadata records:77TRAIN candidates/104protected/22refused. No transcription, annotation geometry or native pixels decoded; frame/label truth unestablished.',extra,'Restricted metadata identity/split gate; preserved outcome-informed parser revision',bindings)))
