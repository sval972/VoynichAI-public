from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E494_preregistration.json');f=load('data/metadata/E494_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E494/v1/summary.json');a=load('results/E494/v1/independent_recursive_audit.json');assert a['status']=='pass' and all(r['status']=='CENSORED' and r['solutions_found']==0 for r in s['case_rows']);check_guard('E494_COMPLETE_KNOWN_WORDSET');check_guard('E494_COMPLETE_WORDSET_AUDIT')
report='reports/E494_COMPLETE_KNOWN_WORDSET_DICTIONARY_REPORT.md'
Path(report).write_text('''# E494 — More known words alone do not make the search ready

All718word occurrences of the first fixed known source are supplied as constraints, with219opaque BASE_MARKunit types. Three dictionaries: full source473words, first actual word removed472, next-sourceNepali399. The model remains injective nonempty literal unit expansions of at most16codepoints. The actual full key is valid and fits every word in the full-source arm.

All three cases hit250,000word checks and remain CENSORED, with zero returned keys. Source-arm nodes898,390; removed-answer898,503; next-source558,353. No result excludes the actual key, a language or a script. P1 independent recursive-versus-explicit-stack implementation replay agrees exactly:2,355,246nodes/750,000word checks, no keys. P2 no complete full-source case supports recovery; P3 actual key cannot fit the removed-answer dictionary by construction. Increasing evidence alone has not demonstrated a usable search at these limits.

Twentyfour inherited/adapter fixtures pass. Outputs frozen before audit. Audit worker explicitly uses recursion limit12,000 to enable the separate recursive implementation and restores its previous1,000limit. E493's earlier process limit and depth-failure record are unchanged. Both implementations share the search design/literal operations; this is computational correctness, not independent historical validation.

Producerbody603.62seconds/guard605.06; auditguard595.26seconds. The protocol checks its600second deadline between bounded arms; producer finishes about3.62seconds beyond that target in its last bounded arm, retained rather than hidden as a strict wall-clock cutoff. User notified before producer and again before sustained audit. All storage monitoring clean. No native/protected exposure, image/model/source/tokenization change or Azure resources.

The later separateE495/E496gate work supplies a justified next intervention: reject impossible partially assigned keys using all word constraints before extending them. It does not alterE494's algorithm, evidence or limits. Next qualify that integrated forward search independently and retest these exact input sets. Full-source words are already-exposed modernTRAIN, not historical/Voynich meanings or fresh validation.

## Plain-language explanation

**Question.** Will using the whole known text, rather than six words, let the search find its real key?

**Approach.** We used all718words and kept the encoding model and three dictionary-control types fixed.

**Findings.** Every case reached its search limit without finding a key. This includes the case where the real key definitely exists. The independent audit agrees.

**Limitations.** An unfinished search is not evidence that the source language is wrong. More text helps only if the algorithm can use it efficiently.

**Next step.** Make impossible partial assignments fail earlier, then rerun the same inputs. The separate gate tests provide a sound basis for that change.
''',encoding='utf8')
dump(Path('results/E494/retention_validation.json'),dict(status='preserved_full_wordset_all_censored',words=718,unit_types=219,cases=3,actual_key_recovered=False,independent_exact_replay=True,producer_last_arm_over_between_arm_deadline_target=True,no_native_language_evidence=True))
print(dict(sealed=seal('E494',report,'E494 complete718knownwords/219units stillallthreecases censored/zero keys;2,355,246nodes/750000checks exactlyreplayed. Lastboundedarm3.62seconds beyond deadline target disclosed; no native inference.', ['src/statistics/unit_expansion_dictionary_iterative.py','src/statistics/unit_expansion_dictionary_on_demand.py','tools/E492_independent_on_demand_replay.py','tests/test_unit_expansion_dictionary_iterative.py','tests/test_unit_expansion_dictionary_on_demand.py','tests/test_unit_expansion_dictionary.py'],'Already-exposed complete known word constraints; all incomplete searches and timing retained',bindings)))
