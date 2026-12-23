from pathlib import Path
import sys,gzip,json,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E193/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass';rows=[json.loads(x) for x in gzip.decompress((O/'reference_records.jsonl.gz').read_bytes()).decode('utf8').splitlines()];diag=load('logs/research_continuation_to_5pct/E193_empty_reference_diagnostic_v1.json');p=Path('reports/E193_SEEDLING_REFERENCE_QUALIFICATION_REPORT.md');assert not p.exists();t='''# E193 — Reference text qualified; eight short files and header assumption retained

2026-10-04. Corpus qualification, no language ranking or native text access.

## Question, frozen roles and actual exposure

E192 recovered the historical SeedLing source candidate. Before any translation decoding, E193 assigned every byte of each of its388regular payloads to a fixed role. First min(4,total) raw LF-terminated lines were assigned DOCUMENTARY_HEADER_REFERENCE, then remaining body lines were split into first floor66% REFERENCE_TRAIN, next floor17% CAL_CLOSED and remainder FINAL_CLOSED. This is an ordered line split, not a reproduction of an unknown original split by words or characters. All filenames/base-ID variants, byte boundaries/hashes and source uncertainty remain separate.

Only the allocated first-four-line reference prefix and REFERENCE_TRAIN ranges were decoded, using strict UTF8. No CAL/FINAL strings, word counts, character counts or features were decoded or computed. These range allocations are immutable. Two fixed views are LITERAL_WS (Unicode whitespace split with case/marks/finals retained) and LETTER_RUN_NFC_LOWER (NFC then lowercase; contiguous letters with attached marks; other characters delimit). No final folding, vowel removal, NFKC, transliteration, variant merging or long-word removal occurred.

## Complete reference counts

| View | Nonempty member records | Tokens | Token codepoints | Tokens longer than50 |
|---|---:|---:|---:|---:|
''';expected=[]
for k,z in s['view_counts'].items():
 a=[k,str(z['documents']),str(z['tokens']),str(z['codepoints']),str(z['longer_than50'])];expected.append(a);t+='| '+' | '.join(a)+' |\n'
t+='''
All388allowed-range decodings pass strict UTF8 and exact re-encoding. Both views have380nonempty REFERENCE_TRAIN records. The declared all-reference-nonempty readiness diagnostic therefore FAILS; no file was dropped to turn it into a pass. Counts above exclude the allocated first-four-line prefix, whose literal text is separately preserved. Python3.12.14/Unicode15.0.0 fix normalization semantics.

## Eight empty-reference records and documentary mismatch

| Member | Raw LF lines | Body lines | Allocated reference-body tokens |
|---|---:|---:|---:|
'''
for z in diag['records']:t+=f"| {z['name']} | {z['total_LF_lines']} | {z['body_lines']} | 0 |\n"
t+='''
The eight empty bodies have one to three source lines, rather than invalid UTF8. One is only a newline; others contain short texts, and some include literal unknown markers. Their source bytes and allocated-prefix text remain preserved. Hauer reports eight formatting exclusions and380entries, so these short members are plausible candidates for those exclusions. This is an inference from matching counts and short format, not documentary identification of the original eight; no exclusion list was supplied by the authors here.

Inspection of permitted first-four-line reference samples for English, Hebrew, Arabic and German shows titles/preamble translation content, not the original metadata header described in the SeedLing paper. **Observation:** the archived translations are not uniformly in the presumed original four-metadata-line form. **Limit:** the DOCUMENTARY_HEADER_REFERENCE label is an allocation name, not verified header semantics. Its translation content is already exposed reference material. No boundaries were reassigned or closed text opened. A future experiment may explicitly combine the two already permitted adjacent reference ranges, documenting that change; original E193 counts and failed readiness stay unchanged.

Filename metadata groups360base IDs; these are not certified360languages. Related orthographic/variant files cannot count as independent language confirmations. Modern UDHR text also differs in genre/time from medieval Voynich; document-source recognition alone is not historical language identification.

## Independent verification and preservation

Fourteen scientific fixtures pass. A separately written raw-LF enumerator and Unicode tokenizer reconstruct all388member records,1,552role ranges and every stored reference token. Every original payload byte hash, role hash, allowed-range UTF8 roundtrip, normalization audit, count and named readiness diagnostic agrees. Invalid UTF8 in an invented closed range stays undecoded. Both guarded workers finish without new storage faults. Prior artifacts retain their checksums. No classifier, translation hypothesis, GPU run or Azure resource was used in E193; E191 GPU replay continues separately.

## Plain-language explanation

**Question.** Can the old multilingual files be prepared without looking ahead at the text reserved for later tests?

**Approach.** We assigned exact byte ranges before reading the translations, then read and checked only the reference portion. We kept two clearly named ways of dividing it into words and retained every original file.

**Findings.** All allowed text is valid UTF8. Eight files are too short to have a reference body under the declared rule, leaving380nonempty bodies. They may explain the later paper's eight exclusions, but we do not yet know that. We also found that the supposed metadata prefix actually contains translation text in inspected examples.

**Limits.** The split and counts are our documented preparation, not proven replicas of the2016study. Recognizing these modern translations would not establish what language Voynich represents. Reserved text remains closed.

**Next step.** Register a fixed known-source comparison using the recovered corpus, explicitly specifying whether the already-read prefix joins the reference text. Evaluate the original repeated-letter and symbol-frequency scores alongside a word-length comparison, retaining missing coverage, tied answers and tests where the correct base-ID group is absent. Keep the final portions and Voynich evaluation closed.

[Protocol](../experiments/E193_seedling_reference_protocol_v1.md), [role manifest](../results/E193/v1/role_manifest.json), [complete summary](../results/E193/v1/summary.json), [validation](../results/E193/v1/validation.json), [header-only source report](E192_SEEDLING_ARCHIVE_HEADER_REPORT.md).
''';assert all(x in t for x in ['**Question.**','**Approach.**','**Findings.**','**Limits.**','**Next step.**']);p.write_text(t,encoding='utf8');dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),reference_count_rows=2,empty_reference_rows=8,all_reference_nonempty_gate_failed_retained=True,closed_text_decoded=False))
