from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E533_preregistration.json');f=load('data/metadata/E533_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E533/v1/summary.json');a=load('results/E533/v1/independent_finite_adapter_family_audit.json');assert a['status']=='pass';check_guard('E533_SEGMENTED_LEXICON_QUALIFICATION');check_guard('E533_FINITE_ADAPTER_FAMILY_AUDIT');report='reports/E533_KNOWN_ENCODER_CONSISTENCY_ADAPTER_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E533 — A known encoder rule rejects old wrong keys, but leaves a countermodel

All80E498search-returned wrong keys fail the extra known BASE_MARK encoder-consistency condition. The actual known key and E500alphabet-preserving wrong swap remain consistent for all718words. The predicate receives only each candidate's decoded text and emitted units; it does not receive the correct word. This supports both registered diagnostics, explicitly outcome-informed from already exposed TRAIN mismatches.

This is a different, stronger family assumption, not a rescue of E498/E522. The original general variable-string model did not promise the source's letter-plus-following-marks boundaries; its wrong keys could produce dictionary words while shifting those boundaries or combining several letters into one unit. E468's known synthetic generator does specify that partition. We do not know the manuscript's primitive units, and abbreviations or other encoders could violate this extra rule. No new native language or unit interpretation follows.

The qualified adapter labels literal plaintext units and observed cipher IDs with separate reversible one-codepoint surrogate alphabets, permitting the unchanged joint lexical substitution engine to operate over complete unit sequences. Surrogates are opaque mathematical labels; raw words/Unicode, original IDs, all occurrence positions and exact duplicate-constraint mapping remain preserved. Mode is supplied, not inferred. Parsing words into these units is an explicit hypothesis representation, not a silent source update.

Seventeen scientific fixtures pass. The complete1,024-case toy matrix agrees with independent brute-force enumeration of10,240injective finite codebooks, yielding768complete solution occurrences. The independent partition replay also verifies all58,876known word/key predicates. No full718-word inference was run in this experiment, and a necessary consistency check cannot supply a unique shared key. Both storage guards close cleanly in aboutthree seconds.

The still-consistent E500wrong key is important: restoring the correct known unit rule does not automatically resolve meaning. Independent syntax/source evidence or additional observations may be needed, and even plausible context previously preferred wrong candidates. The modern source's punctuation/marker uncertainty remains; no repair or normalized spelling was introduced.

Next perform separately frozen full-source inference under the stricter known family. Break accidental numeric/lexical label-order correspondence through independent surrogate relabelings, compare complete solution sets and preserve censoring. The source constructor assigns canonical unit IDs; retrieval order alone must not be presented as discovery. No native/protected text/images, new source, training, network, GPU/Azure or phonetic assignment occurred here. E532's independent compressed-byte transfer may continue but provides no input to these tests.

## Plain-language explanation

**Question.** Can the way the known reference cipher groups letters help reject wrong readings?

**Approach.** We asked each candidate to obey the same grouping rule used to create that control, while keeping the earlier broader experiments unchanged.

**Findings.** All80old wrong keys break that rule. The correct key fits it—but so does a carefully constructed wrong key.

**Limitations.** We know the rule only because this is a constructed reference example. We cannot assume Voynich uses it, and the surviving wrong key shows that the rule is not enough by itself.

**Next step.** Search the complete known control under the explicit stronger rule, using changed label presentations to check that results do not depend on convenient numbering.
''',encoding='utf8')
dump(Path('results/E533/retention_validation.json'),dict(status='pass_fixed_unitizer_adapter_known_rule_only',toy_cases=1024,codebooks=10240,complete_solution_occurrences=768,known_word_predicates=58876,old_wrong_keys_encoder_inconsistent=80,actual_and_countermodel_consistent=True,no_full_source_inference_yet=True))
extra=['src/statistics/segmented_lexical_adapter.py','tests/test_segmented_lexical_adapter.py']
print(dict(sealed=seal('E533',report,'E533extra known BASE_MARKencoder rule rejectsall80oldwrongkeys; actual/E500wrongcountermodel eachfitall718words. Adapter17fixtures/1024cases/10240codebooks/58876predicates audited; stronger supplied family, no native rule or unique key inferred.',extra,'Known-generator unit-consistency qualification and outcome-informed TRAIN diagnostic, not native decipherment',bindings)))
