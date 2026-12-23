from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E410_preregistration.json');audit=load('data/metadata/E410_audit_freeze_v1.json');verify_bindings(reg['bindings']);verify_bindings(audit['bindings']);a=load('results/E410/v1/independent_validation.json');s=load('results/E410/v1/producer_summary.json');assert a['status']=='pass'
for tag in ['E410_known_bitset_producer_v1','E410_known_bitset_independent_v1']:check_guard(tag)
report='reports/E410_BOUNDED_KNOWN_BLOCK_REPLAY_REPORT.md'
Path(report).write_text('''# E410 — Same known-source cases produce many valid alternatives

All16 cases/112 planned scopes executed; R2–R5 PASS, R1 UNKNOWN_CENSORED. Seven positives completed:two true-unique keys andfive true-ambiguous key sets, all retaining the supplied true key. Nine positives are censored, so all-positive complete readiness fails. Across96 omissions:16 complete no-match,26 complete ambiguous and54 censored; no complete wrong-unique key in this sample. A capped answer set cannot establish absence, uniqueness or exclusion of an unobserved true key.

Across all112 scopes:63 CENSORED,2 TRUE_UNIQUE,5 TRUE_AMBIGUOUS,16 NO_MATCH,26 AMBIGUOUS. Censor reasons are49 solution-limit,13 compatibility-intersection-limit andone cooperative-time-limit. All2,476,269 retained answers independently forward-verify, as do1,791,581 local candidates in16 explicit positive root sets and96 omission-filter references. Every found global key is injective/prefix-free, owns only used units, parses all six literal queries and gives words in the exact current inventory. Original supplied keys occur in no omission answer. Seven independent forward-check fixtures and seven qualified solver fixtures pass. Toy aliases/caps refuse key uniqueness appropriately.

The source selection, six words, full encoding leads and inventories remain exactly E407's16 constructed cases from unchanged E377 selections. Only the qualified exact implementation and prospective resource policies differ. Used laboratory unit lengths1/2/3 with distinct PUA leads are supplied truth, not native units. Arabic/English/Hebrew-final/Latin-expanded inventories have3,211/1,112/2,938/2,554 types and restricted genre coverage; counts are not a fair language ranking.

Fixed limits50,000solutions/500,000nodes/1,000,000rootvisits/10,000,000compatibility intersections/30cooperative seconds per run. Maximum observed rootvisits4,063/nodes407,933/intersections10,000,000/solutions50,000. Maximum search elapsed30.00048s; cooperative time is not a certified hard deadline. Full roots checkpoint before global join. Omission roots reference exact positive roots with the omitted literal word excluded, canonical hashes independently verified. All found keys/routes/outputs/counters/censoring are retained; completeness of realistic COMPLETE searches is conditional on the qualified algorithm, not independently exhaustive beyond finite E409. No full-state global-search trajectory replay.

Producer1146.22s (~19.1min, longer than2–10min estimate but within1200second overall budget); guard1148.86s. Independent358.06s (~6min); guard closes cleanly. Producer artifacts45,434,200bytes, below1GiB plan. Audit RSS sampled872,501,248bytes, below2GiB planning value at that sample; continuous process peak not certified. Physical events clean. E407's unfinished search/overrun remain unchanged. No native/protected values, new source decode/download, GPU or Azure.

Observed key ambiguity must be distinguished from literal word-output ambiguity. Multiple unit keys may or may not produce the same six-word tuple. A separately registered equivalence analysis will examine all retained outputs with capped lower bounds unchanged, then a separately frozen bounded native application may probe structural fits. No key, language, glyph boundary or manuscript translation is adopted here.

## Plain-language explanation

**Question.** Can the improved solver handle the same known cases, and what happens when a correct word is removed?

**Approach.** We used all the originally fixed cases and checked every retained proposed key by applying it back to the encoded words. Search limits keep difficult cases from running indefinitely, while preserving partial answers.

**Findings.** Seven known cases finished and kept the correct key; most of those also had alternatives. Nine known cases andmany missing-word cases hit limits. Completed missing-word tests either had no answer or multiple alternatives. Millions of retained answers are structurally valid, but structural validity does not tell us which answer is historically correct.

**Limitations.** A capped search is unfinished. The vocabularies and invented codes are limited controls, and the number of matches cannot identify Voynich's language. Different keys can sometimes produce the same words, so key uncertainty and reading uncertainty need separate checks.

**Next step.** Measure that distinction over these saved results, preserve every cap and failure, and then separately test the same six Voynich strings against all four unchanged vocabularies as an exploratory structural experiment.
''',encoding='utf8')
dump(Path('results/E410/retention_validation.json'),dict(status='pass',all16_cases112_scopes_preserved=True,all2476269_answers1791581_roots_and96_references_forward_verified=True,predictions=a['predictions'],positive_censored=9,all_positive_complete_readiness=False,old_E407_incomplete_unchanged=True,no_native_or_protected_values_or_translation_claim=True))
bindings=dict(reg['bindings']);bindings.update(audit['bindings']);bindings['data/metadata/E410_audit_freeze_v1.json']=sha('data/metadata/E410_audit_freeze_v1.json')
note='E410 known-source replay:all16cases/112scopes,2true-unique/5true-ambiguous positives/9capped;63capped overall.2,476,269 answers/1,791,581 roots/96references forwardverify. R1UNKNOWN_CENSORED/R2–R5PASS; no complete true-missing/wrong-unique key, positive readiness false.19.1min/45.4MB/clean guards, E407 unchanged. Next reading-equivalence analysis and bounded native structural probe, no key/language adoption.'
print(dict(status='sealed',paths=seal('E410',report,note,['tests/test_E410_forward_checks.py'],'Same known-source scopes under bounded exact joins, all retained answers verified with censor uncertainty preserved',bindings)))
