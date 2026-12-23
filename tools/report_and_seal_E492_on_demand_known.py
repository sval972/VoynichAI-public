from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E492_preregistration.json');f=load('data/metadata/E492_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E492/v1/summary.json');a=load('results/E492/v1/independent_CPS_audit.json');assert a['status']=='pass' and s['complete']==0 and s['censored']==12 and s['actual_keys_returned']==0
check_guard('E492_ON_DEMAND_KNOWN_INFERENCE');check_guard('E492_ON_DEMAND_KNOWN_AUDIT')
report='reports/E492_ON_DEMAND_KNOWN_DICTIONARY_REPORT.md'
Path(report).write_text('''# E492 — On-demand search also remains incomplete on the same known controls

P1independent explicit-stack replay passes, including twelve qualified toy cases and every natural-control key/status/node/wordcheck. P2no complete full-source cases establish actual-key recovery; P3actual keys absent underremoved-answerconstraints as designed. SameE490twelve inputs/sixwordsequences/fullvocabularies, sameinjectiveunit→nonemptyliteralstringmax16model. Newglobalcaps have different meanings fromE490local/jointcaps, so this is not a fair-runtime or identical-budget benchmark.

All12cases CENSORED, zeroactualkeys recovered. Sanskrit/Nepaliarms returnzero;Hindi/Marathiallthreearms return128each,768total. The newsearch eliminates localrelationtruncation, but its globalcensoring still cannotproveabsence or key uniqueness. Repeatedfull-dictionaryfits underbothcorrectandmisleadingdictionarycontrols remain model-compatiblealternatives, not translations/languageprobabilities. Do not choose a returned key because it happens to produce appealing words.

Eleven fixtures pass; outcomes frozenbeforeaudit. Independent4,603,551nodes/869,716wordchecks/768globalkeys replay, usingexplicitcontinuations and copiedpartialkeys ratherthanrecursiveproductionsearch. Sharedliteraloperators; no independentlanguage/historyexpertise. Guardproducer11.05seconds/audit13.01seconds, no physicaldiskerrors. No native/protecteddata/images/cloud/modelchanges. NaturalcontrolsaredependentmodernalreadyexposedTRAIN.

This bounded six-word setup provides too little demonstrated leverage for the unrestricted string model. Next increase the amount of fixed known-text constraint evidence under a separately registered test, rather than treating failed search as evidence against a language. A full-wordset test needs an iterative engine to avoid recursive depth failures; qualify that on finite and long source-free cases first. Preserve allE490/E492failures and source selections.

## Plain-language explanation

**Question.** Does sharing the current key earlier solve the known-text test?

**Approach.** We ran the same six words and dictionaries with the new search.

**Findings.** It still stops before finishing and does not recover a real key. Some correct and misleading dictionaries produce many alternative keys.

**Limitations.** Six words have not shown enough power to resolve this broad model. An unfinished result is not a language rejection or decipherment.

**Next step.** Qualify an engine that can handle a much larger fixed set of word constraints, then test whether additional known text actually helps.
''',encoding='utf8')
dump(Path('results/E492/retention_validation.json'),dict(status='preserved_all_censored_on_demand_known_controls',cases=12,actual_keys_recovered=0,alternative_keys=768,exact_stack_audit=True,no_native_language_evidence=True))
print(dict(sealed=seal('E492',report,'E492 same12known dictionary controls allcensored/zeroactualkeys/768alternatives;4,603,551nodes/869,716wordchecks exactlyaudited. No native-language inference.', ['src/statistics/unit_expansion_dictionary_on_demand.py','tests/test_unit_expansion_dictionary_on_demand.py','tests/test_unit_expansion_dictionary.py','tools/E492_independent_on_demand_replay.py'],'Same already-exposed knownTRAINinputs under new global-capped on-demand engine, no fair-budget claim',bindings)))
