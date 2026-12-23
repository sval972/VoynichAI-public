from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E498_preregistration.json');f=load('data/metadata/E498_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E498/v1/summary.json');a=load('results/E498/v1/independent_recursive_forward_audit.json');assert a['status']=='pass';check_guard('E498_FORWARD_COMPLETE_WORDSET');check_guard('E498_FORWARD_WORDSET_AUDIT');rows=s['case_rows'];assert [r['status'] for r in rows]==['CENSORED','COMPLETE','COMPLETE'] and [r['solutions_found'] for r in rows]==[80,0,0] and not rows[0]['actual_key_returned']
counts=collections.Counter(rows[0]['word_reconstruction_exact_counts']);assert dict(counts)=={710:33,711:20,712:8,709:18,713:1}
report='reports/E498_FORWARD_COMPLETE_KNOWN_WORDSET_REPORT.md'
Path(report).write_text('''# E498 — Forward pruning finishes two exclusions and returns high-fit but wrong keys

The same718known Sanskrit word occurrences/219units and three E494dictionaries were retested with qualified necessary forward pruning. The full-source arm returns80complete compatible keys but reaches250,000word checks and remains CENSORED. Actual key not returned: P2FAIL under this bounded search, not evidence that the actual encoding is impossible. The first-word-removed and next-source dictionary arms now exhaust their searches with zero keys. These are conditional model/dictionary exclusions, not language or script rejections.

Every returned key reads all718words into the full-source dictionary. Yet none is the actual key or reconstructs every actual word:18keys get709exact words,33get710,20get711,eight get712andone gets713. Thus actual word identity is98.7–99.3%, stillfive to nine wrong words per key. Complete dictionary fit does not certify the key or every reading. Counts concern already-exposed knownTRAINand a supplied full vocabulary, not native translation accuracy.

Full-source nodes378,757/gate calls37,827/pruned branches713,288; removed-answer51,853/21,411/183,460; next-sourceinitial relaxation fails after399gate calls, zero search nodes. Main718occurrences remain;473distinct forward constraints are shared only as a derived cache view. Additional gate-call budget and static-index improvements mean CPU budgets are not identical toE494; observed producer body15.10seconds versus603.62previously is a local execution comparison, not a general speed guarantee.

P1independent recursive in-place-key versus copied-key continuation replay passes all counters/results:430,610nodes/59,637gatecalls/80keys and57,440word-key memberships. Fourteenfinite cases anddeepcasealso match. Relaxation predicate shared; its separate E495/E496finite/memoized validation is linked. Worker-only recursionlimit restored to1,000. Thirteen currentv2fixturespass; originalE497wrong-expectation failure preserved. Frozen before audit. Producer/auditguards17.07/12.95seconds, no physicalstorageerrors. No native/protecteddata, images, models, cloudresources orpublication.

Next diagnose disagreement/changed-unit coverage and formal identifiability in the known source. Find whether rare isolated units or boundary ambiguity permit alternative keys even with all word constraints. Do not increase old limits merely to select the known actual answer, and do not treat the high-fit list as native meaning evidence. E494andallpreviousfailedcasesremain unchanged.

## Plain-language explanation

**Question.** Does rejecting impossible partial guesses earlier help the whole-text search?

**Approach.** We reran the same known text and dictionaries with the verified check built in.

**Findings.** The run became much faster locally. Both misleading dictionaries finish with no key. The correct dictionary yields80possible keys, each fitting every dictionary constraint, but each misreadsfive to nine known words and none is the real key.

**Limitations.** Even99%word identity on a known artificial encoding does not mean we decoded Voynich. The search is unfinished, and dictionary fit alone cannot certify meanings.

**Next step.** Identify exactly which words and unit relationships remain ambiguous, then decide what additional evidence or model restriction is justified.
''',encoding='utf8')
dump(Path('results/E498/retention_validation.json'),dict(status='preserved_forward_gain_actual_key_not_recovered',full_source_status='CENSORED',compatible_keys=80,actual_key_recovered=False,complete_zero_control_arms=2,exact_word_counts=dict(counts),no_native_translation_evidence=True))
print(dict(sealed=seal('E498',report,'E498 same718knownword constraints: two control searches completezero,fullsourcecensored80wrongkeys with709–713correctwords. Exact80keys/57440memberships auditpass;no native translation.', ['src/statistics/unit_expansion_dictionary_forward.py','src/statistics/partial_dictionary_relaxation.py','tests/test_unit_expansion_dictionary_forward_v2.py','tests/test_unit_expansion_dictionary.py','tools/E498_independent_recursive_forward.py'],'Same known full word-set forward pruning with shared qualified gate, high word fit not actual-key certification',bindings)))
