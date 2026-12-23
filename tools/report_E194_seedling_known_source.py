from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E194/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E194_seedling_known_source.py');p=Path('reports/E194_SEEDLING_KNOWN_SOURCE_REPORT.md');assert not p.exists();t='''# E194 — Repetition patterns help known-source ranking; absent-source acceptance fails

2026-10-04. Frozen recovered-source calibration, not a Voynich language identification or exact2016replication.

## Question, source and exposure

Using the historically pinned SeedLing archive, does the published repeated-letter partition statistic identify known source groups better than word length alone? Can its nearest-distance score distinguish known groups from cases with the correct group removed?

All388source files and360literal filename base IDs/variants remain separate. E193's already exposed first-four-line prefix contains translation content in inspected samples. E194 explicitly pooled that permitted prefix with the permitted reference body before opening CAL, leaving E193's original roles/counts/failed nonempty diagnostic unchanged. Queries use only previously frozen CAL byte ranges; no FINAL/native/old image-heldout text or pixels were opened. All388CAL ranges strictly decode asUTF8, but eight are empty under the frozen line allocation. They remain in the nominal denominator.360IDs are metadata groups, not certified360independent languages.

Two preregistered token views retain literal whitespace tokens or use NFC/lowercase Unicode letter runs with attached marks. No additional normalization/selection/threshold search. The unchanged Hauer/Kondrak2016CCBY-SA4.0 ProbDist.pm computed every pattern and sorted-frequency feature with removalregexempty/threshold0. The pattern's >50codepoint exclusion is retained; word-length masses come from that same retained pattern population. Frequencies retain all token characters. Clean token serialization has oneASCIIspace between words and a finalLF; this differs from unknown original preprocessing and split units.

Nearest decisions retain all references within absolute1e-12of the finite minimum. One tied baseID gives a unique groupdecision; multiple baseIDs or nofinitecandidate is unresolved. Absent-source tests remove every reference sharing the query'sbaseID, including all variants. No lexical identity or decoded character/sound is used by these invariant scores.

## All six fixed configurations

Accuracy uses all388nominalqueries; unscorable/tied/wrong cases count incorrect. Everyconfiguration has380scorablequeries. Equal-base-ID macros weight each metadata group equally rather than each file.

| View | Method | Unique correct base IDs | Unique correct documents | Nominal accuracy % | Equal-ID macro % | Eligible absence cases | Max known nearest distance | Min absent nearest distance | Absence gate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
''';expected=[]
for key,z in s['configurations'].items():
 view,method=key.split('__');a=[view,method,str(z['unique_correct_base_ID_queries']),str(z['unique_correct_document_queries']),f"{100*z['nominal_accuracy']:.6f}",f"{100*z['equal_base_ID_macro_accuracy']:.6f}",str(z['eligible_queries']),f"{z['max_known_minimum']:.12f}",f"{z['min_absent_minimum']:.12f}",'PASS' if z['absence_gate_pass'] else 'FAIL'];expected.append(a);t+='| '+' | '.join(a)+' |\n'
t+='''
The primary LETTER_RUN_NFC_LOWER/ORIGINAL_PATTERN recognizes329/388base-ID queries,84.793814%, passing the predeclared80%known-source target. Its word-length diagnostic recognizes271/388,69.845361%. This is a net58additional correct queries; paired disagreement below records both directions. Both pattern configurations pass80%; no configuration was selected on CAL. Sorted-frequency accuracy changes substantially across the two fixed preprocessing views, from87/388literal to253/388letter-run queries. These comparisons are descriptive of entire declared views, not isolated causal estimates of punctuation, case or diacritics.

## Pattern-versus-length decisions

| View | Same unique decisions | Both unresolved | Pattern correct / length wrong | Length correct / pattern wrong |
|---|---:|---:|---:|---:|
''';agreerows=[]
for z in s['pattern_length_agreement']:
 a=[z['view'],str(z['same_unique']),str(z['both_unresolved']),str(z['pattern_correct_length_wrong']),str(z['length_correct_pattern_wrong'])];agreerows.append(a);t+='| '+' | '.join(a)+' |\n'
t+='''
**Observation:** repeated-letter information improves these broad same-source decisions beyond retained-population word length alone. **Inference:** the published pattern statistic has useful controlled recognition signal in this recovered corpus; it is not wholly a word-length statistic. This does not contradict E061's high pattern/length agreement on its narrower already-exposed four-language Bible controls. Different sources, coverage and preprocessing answer different questions; E061's24acceptance failures remain unchanged. Neither agreement nor disagreement quantifies a semantic or Hebrew-specific cause.

## Known-absent-source gate and interpretation

Eligibility is fixed: strict query decoding, at least100viewtokens, supported reference/query features and finite known/absent comparisons. Missing/short support is listed for every query, not silently discarded. Allsix configurations have at least300eligiblequeries, but none has all eligible closed decisions uniquely correct or strict max-known/min-absent separation. Every absence gate FAILS, all thresholds remain unavailable. The primary max-known nearest distance is about.6475while some absent-group nearest distance is about.0141. These are extrema over different cases, not a calibrated probability.

A useful nearest-candidate rank is therefore not a reliable rule for deciding whether the actual source is represented. A close match alone cannot justify calling Voynich Hebrew, any other language or even language. This same-source/genre calibration does not certify recognition across centuries or scribal systems. Related orthographic variants and translations of the same UDHR are dependent evidence. No trial decipherment, native rank, character key, translation or sounds were computed.

The388archive files, eight short/empty-query members and380scorablequeries are consistent with the later paper's count, but exact identities of its exclusions, original normalization and split boundaries remain undocumented. The numeric resemblance of our accuracy to the reported85.5%pattern result is not proof of exact reproduction.

## Verification and preservation

All37scientific fixtures pass, including fixed tie/absence policy, Decimal score examples and preserved original probability references. Independently reconstructed raw byte ranges and Unicode token loops reproduce all388records and1,552serialized inputs/original feature cases. Integer counts reconstruct original module features within1e-12. A separate scalar math.fsum/sqrt implementation verifies all903,264matrix values and infinity cases, maximumdistance difference below3e-15, far inside the frozen1e-12limit. Every tie/group decision, rank, eligibility reason, summary and predicate agrees. Original module/source/runtime hashes and prior seals pass.

Worker finishes in about59seconds, full guardedworker62seconds; independent guarded audit about48seconds. All guards record no newstoragefaults. No GPU/Azure/newpackage/publication/contact/reset. FINAL/native data remain closed. All matrices, cases, serialization, decisions and failed gates are preserved locally.

## Plain-language explanation

**Question.** Can the old study's repeated-letter method recognize texts whose source labels we already know, and does a close match tell us when the real source is missing?

**Approach.** We compared reserved passages against earlier portions of the recovered multilingual files. We kept two fixed ways of preparing words and compared repeated-letter shapes, character-frequency shapes and word length. We also removed the correct source group and retained every answer.

**Findings.** The main repeated-letter method got about85%of the388source-group questions right, versus about70%using word length alone. So repeated-letter structure adds useful information here. But all six configurations failed the rule for reliably separating genuine source matches from misleading close matches when the right source is absent.

**Limits.** These are modern translations of one document, and some source groups are related variants. The exact earlier preparation is unknown. A best match still does not establish the language of an unknown manuscript, and none of this reads a Voynich word.

**Next step.** Preserve the improved source audit and failed absence gates. Use independently justified historical/mechanism/glyph or known-answer evidence for further decipherment work; do not tune a threshold or normalization on these exposed queries to produce an attractive Voynich label. Separately register any untouched-source evaluation before opening it.

[Protocol](../experiments/E194_seedling_known_source_protocol_v1.md), [all configurations/rows](../results/E194/v1/configurations.json), [summary](../results/E194/v1/summary.json), [independent validation](../results/E194/v1/validation.json), [reference preparation](E193_SEEDLING_REFERENCE_QUALIFICATION_REPORT.md), [earlier controls](E061_ORIGINAL_METRIC_CONTROL_REPORT.md).
''';assert s['primary_nominal80percent_gate_pass'] and not s['primary_absence_gate_pass'];assert all(not z['absence_gate_pass'] for z in s['configurations'].values());actual=[[x.strip() for x in line.split('|')[1:-1]] for line in t.splitlines() if line.startswith('| ') and line.split('|')[1].strip() in ('LITERAL_WS','LETTER_RUN_NFC_LOWER')];assert actual==expected+agreerows;assert all(x in t for x in ['**Question.**','**Approach.**','**Findings.**','**Limits.**','**Next step.**']);p.write_text(t,encoding='utf8');dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),configuration_rows=6,agreement_rows=2,numeric_table_cells_verified=50,all_failed_absence_gates_retained=True,FINAL_or_native_exposed=False))
