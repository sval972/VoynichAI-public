from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E490_preregistration.json');f=load('data/metadata/E490_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
s=load('results/E490/v1/summary.json');a=load('results/E490/v1/independent_stack_audit.json');assert a['status']=='pass' and s['status_counts']=={'CENSORED':12}
check_guard('E490_KNOWN_DICTIONARY_INFERENCE');check_guard('E490_KNOWN_DICTIONARY_AUDIT')
correct=[r for r in s['case_rows'] if r['arm']=='FULL_SOURCE_DICTIONARY'];assert len(correct)==4 and all(r['actual_key_fits_assumed_vocabulary'] for r in correct) and not any(r['actual_key_returned'] for r in correct)
report='reports/E490_KNOWN_FULL_DICTIONARY_INFERENCE_REPORT.md'
Path(report).write_text('''# E490 — All known full-dictionary searches are incomplete; no actual key recovered

The model is tested on already exposed knownTRAINmodern Sanskrit/Nepali/Hindi/MarathiBASE_MARKcontrols, six fixedE475words per source and full source vocabularies. It receives word dictionary sets, not aligned plaintextcribs. Twelve cases run under unchanged bounds: four full dictionaries, four with the first actual word removed, four cyclic next-source dictionaries. The correct key is in the model and all six actual words belong to each full-source dictionary.

All twelve are CENSORED; every joint search reaches a declared limit, and every case also has incomplete local relations. Zero actual keys recovered in any arm. Eight cases return no keys; one wrong-sourcecase returns48, and all three Marathicases return128each,432total. Those are compatible partial-list alternatives, never exhaustive findings. Zero returns cannot exclude the actual source, and128keys cannot certify meaningful ambiguity counts/probabilities or native language.

Two of four full-sourcecases retain the actual local assignment in every word relation (Nepali/Hindi), but their joint search still misses it. Sanskrit's local caps omit actual assignments in three words; Marathi's omit one. Each removed-answerarm cannot return the actualkey by construction. All four cyclic wrong dictionaries omit at least one selected actual word, but overlap was computed rather than assumed. Some wrong keys fit all six supplied dictionary constraints, as expected in an expressive model. This is not a natural error-rate estimate or evidence that their meanings are correct.

Eleven scientific fixtures pass. Frozen outputs independently replayed with explicit stacks:2,520,056localnodes,2,252,190joinchecks,448,736localrows and432returnedglobalkeys; all counts/ordering/relations/keys/caps exactly equal. Thirteen earlier toy cases also replay. Audit calls neither recursive crib nor productiondictionarysolver; literalstring operators shared. Producerbody13.68seconds/guard17.04; auditbody17.45/guard21.58seconds, no physicaldiskerrors.

KnowncontrolsaredependentmodernUDHRtranslations,samewritingfamily,alreadyexposedTRAIN;UnicodeBASE_MARKunits are engineeringconventions, not historicalglyphtruth. Fullvocabularydeduplication defines a modeldomainset only; originalwords/witnesses/tokenization/keys remain intact. No native/protecteddata/images/modeltraining/cloudresources. P1auditpasses;P2no complete full-source cases to support actual-key recovery;P3actual key absent undermissing-answerconstraints as designed. Decoder not ready for a native-language conclusion.

Next qualify an on-demand search that shares current key constraints while generating word candidates, so impossible local candidates are pruned before enormous relation lists are materialized. Keep this model and controls fixed for a later comparison; do not merely increase limits or select favorable word subsets. Retain allE490failures.

## Plain-language explanation

**Question.** Can the dictionary search recover a real key from known encoded text without being told which word means what?

**Approach.** We used six fixed words from each of four known texts, with correct dictionaries and two kinds of misleading dictionary controls.

**Findings.** Every search stopped before finishing. None found the real key, even though it existed in the correct tests. Some misleading dictionaries still produced alternative keys.

**Limitations.** An unfinished search proves neither that a language is wrong nor that a returned key is right. These are modern known-text tests, not readings of Voynich.

**Next step.** Make the search use shared constraints earlier, then retest the same cases. We need a method that can find or reliably reject known answers before trusting it on unknown writing.
''',encoding='utf8')
dump(Path('results/E490/retention_validation.json'),dict(status='preserved_all_censored_known_controls',cases=12,actual_keys_recovered=0,returned_alternative_keys=432,no_native_language_evidence=True,independent_audit=True))
print(dict(sealed=seal('E490',report,'E490 all12knownfull-dictionarycases censored, zeroactualkeys/432alternatives;2,520,056localnodes/2,252,190joinchecks/448,736rows exactlyaudited. No native language inference.', ['src/statistics/unit_expansion_dictionary.py','src/statistics/unit_expansion_crib.py','tests/test_unit_expansion_dictionary.py','tools/E490_independent_dictionary_replay.py'],'Already-exposed knownTRAINdictionary inference and exact bounded-tree audit, not fresh validation',bindings)))
