from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E192/v2');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass';p=Path('reports/E192_SEEDLING_ARCHIVE_HEADER_REPORT.md');assert not p.exists();t=f'''# E192 — Historical multilingual archive identity and metadata verified

2026-10-04. Header-only source qualification; all translation payloads remain quarantined and unparsed.

## Question and source

Can the archive in the project cited by Hauer and Kondrak be recovered with its published identity, and do its member counts fit the documentary descriptions? LR006 located the SeedLing archive at commit15b39d62fe954a4f41f3d90ee2af4ca76ead5e0d, dated before the Hauer code release. E192 downloaded that single pinned source and inspected headers and raw-byte hashes only.

The archive is5,457,920bytes, SHA256`{s['archive_sha256']}`, GitblobSHA1`{s['Git_blob_SHA1']}`. Its Git identity matches both documented repository trees. This proves byte identity with that published archive, not the exact unpublished Hauer input selection or preprocessing.

## Complete inventory and predictions

| Metadata quantity | Observed | Documentary prediction | Outcome |
|---|---:|---:|---|
| Regular translation files | {s['regular_files']} | 388 | PASS |
| Literal filename base IDs | {s['literal_base_ids']} | 352 | FAIL |
| Directory headers | {s['directories']} | Unspecified | Recorded |
| Total members | {s['members']} | Unspecified | Recorded |
| Unknown filename formats | {s['unknown_filename_formats']} | Unspecified | Recorded |
| Duplicate member paths | {s['duplicate_paths']} | Unspecified | Recorded |
| Identical payload groups | {s['identical_payload_groups']} | Unspecified | Recorded |
| Zero-byte regular files | {s['zero_byte_regular_files']} | Unspecified | Recorded |

All388regular names fit the frozen filename pattern; none was filtered or merged. The360base IDs are literal filename metadata, not certified ISO language labels. SeedLing's paper reports352languages, whereas this pinned later archive has360literal base IDs. Hauer reports380retained entries after eight formatting exclusions:388files is consistent with that arithmetic, but their eight identities and whether language/script variants were counted separately remain unresolved. Both original count predictions are retained; count mismatch does not change source identity.

## Original failure and registered amendment

Version1 fails at its first header: the exact raw name `/`, directory type5, size0. Python tarfile represents this root marker as an empty logical name. The original safe-path refusal, worker, log and qualification_failure remain unchanged; original validation is absent. An intermediate preparation draft inferred an empty raw name from the logical name and failed its assertion before any complete inventory. That draft and correction are preserved.

Version2 was registered and locally committed before the complete inventory. It permits only the exact single-slash marker when it is a zero-size directory. Every other absolute path, parent component, backslash, colon, link and unsupported extension is still refused. Raw `/` and empty logical root names are both retained. This exception is solely for read-only metadata inspection; no member was extracted and no payload was decoded as text. No source bytes, bounds, count predictions or acceptance tolerances changed.

## Verification and limits

All15invented archive fixtures pass. Independently written Python tarfile inspection agrees on all389ordered header rows, offsets/types/names/sizes and388payload byte hashes. The verifier independently rebuilds the groups, counts and predicates and checks prior source seals. Both original and version2 storage guards record no new faults. Source identity and amended header qualification pass; original version1 remains failed.

Payload roles remain QUARANTINED_UNPARSED. No translation features, normalization, word counts, character counts, language-model training, language ranking or native/old-heldout exposure occurred. This archive is a stronger source candidate than a current unrelated UDHR snapshot; exact2016benchmark readiness, text fitness, exclusions and rights review remain incomplete.

## Plain-language explanation

**Question.** Can we find and reliably identify the old multilingual text collection behind the Hebrew-language claim?

**Approach.** We followed the citation to its source project, downloaded its old archive and checked its digital fingerprint and list of files. We have not opened the translations themselves.

**Findings.** The fingerprint matches the published archive. It has388translation files, the count expected before the later researchers removed eight. Its filename groups number360rather than the earlier paper's352, so the collections or counting rules differ. The first checker rejected a harmless root-directory marker; a narrowly registered correction passes independent checks, and the failed original check is preserved.

**Limits.** Matching a collection's size does not tell us which eight files were excluded or how the earlier researchers cleaned and divided the text. This does not establish Hebrew or decipher any Voynich words.

**Next step.** Freeze corpus roles and exact byte/line boundaries before reading text, qualify only the designated reference portion, and preserve query portions as closed data for separately registered known-language tests. Any new benchmark must be described as a controlled reimplementation unless the missing original details become available.

[Original protocol](../experiments/E192_seedling_archive_protocol_v1.md), [amendment](../experiments/E192_header_root_directory_amendment_v2.md), [complete inventory](../results/E192/v2/member_inventory.json), [validation](../results/E192/v2/validation.json), [documentary review](LR006_SEEDLING_SOURCE_REVIEW.md).
'''
assert all(x in t for x in ['**Question.**','**Approach.**','**Findings.**','**Limits.**','**Next step.**']);p.write_text(t,encoding='utf-8');dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),numeric_inventory_rows_verified=8,original_failures_preserved=True,plain_language=True))
