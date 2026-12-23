from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E491_preregistration.json');f=load('data/metadata/E491_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E491/v1/independent_keyset_audit.json');assert a['status']=='pass';check_guard('E491_ON_DEMAND_QUALIFICATION');check_guard('E491_ON_DEMAND_AUDIT')
report='reports/E491_ON_DEMAND_DICTIONARY_QUALIFICATION_REPORT.md'
Path(report).write_text('''# E491 — On-demand shared-key search passes finite qualification

P1completekeysets exactlyequal independent injectivecodebookenumeration for the same nine completeE489inputs. P2allthreecapcontrols remainCENSORED/no certifieduniqueness. Twelvecases total:9complete/3censored,24returnedkeys,332nodes/103wordchecks. Eleven scientificfixtures pass. Independent378fullcodebooks/24returnedkeys checked. Knowncompound/wrongvocabularyunique andemptyvocabularyzero outcomes preserved.

The unchanged literalmodel permits injectivenonemptyunitstrings. Newsearch generates wordmatches undercurrentkey before proceeding, avoiding truncatedlocalrelationtables. Dynamicordering usesfewestunboundunits/mostboundoccurrences/mostrepeats/sourceindex, no plaintextanswer. Thisqualificationdoesnotshowfasterknown-natural recovery yet. It excludesneitherlanguagesnorotherwriting/ciphermodels. OriginalE489/E490tools/caps/results intact; searchlimits stillpreventuniqueness/exclusionwhenhit.

Frozenbeforeindependentaudit; auditor enumeratesfinitewholekeys and directlytestswordmembership, no recursiveproductionsearch. Sharedliteralstringoperations. Guards3.01/3.06seconds, nophysicalstorageevents. Zero natural/native/protecteddata/images/cloud/modelchanges. Next separatelyretestsameE490twelveinputsystems usingthisalgorithmanddeclaredglobalcaps; reportactual-key recovery/partialkeymissesratherthanpreferneatdictionaryfits.

## Plain-language explanation

**Question.** Can we use constraints earlier so the search avoids huge incomplete lists of individual word guesses?

**Approach.** The new version carries its current key while matching the next word. Small cases again allow every possible key to be checked independently.

**Findings.** It returns the same complete answer sets and correctly labels capped searches as unfinished.

**Limitations.** This is still a small algorithm check, not evidence of recovered Voynich meanings or better performance on real text.

**Next step.** Run the same known-text dictionary cases and compare results, with all earlier failures retained.
''',encoding='utf8')
dump(Path('results/E491/retention_validation.json'),dict(status='pass_on_demand_qualification',complete=9,censored=3,keys=24,independent_codebooks=378,no_natural_or_native_data=True))
print(dict(sealed=seal('E491',report,'E491 on-demand shared-key search passes12toy cases/11fixtures and378independentcodebooks;capsuncertified,original dictionary failures retained. No natural/native data.', ['src/statistics/unit_expansion_dictionary_on_demand.py','tests/test_unit_expansion_dictionary_on_demand.py','tests/test_unit_expansion_dictionary.py'],'Finite on-demand literal model qualification, not natural-language performance',bindings)))
