from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E499_preregistration.json');f=load('data/metadata/E499_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E499/v1/summary.json');a=load('results/E499/v1/independent_boundary_graph_audit.json');assert a['status']=='pass';check_guard('E499_IDENTIFIABILITY_DIAGNOSTIC');check_guard('E499_IDENTIFIABILITY_AUDIT');classes=collections.Counter()
for r in load('results/E499/v1/key_summaries.json'):classes.update(r['classes'])
assert dict(classes)=={'DIFFERENCES_NOT_EXERCISED':56821,'CHANGED_WORD_READING':619}
report='reports/E499_COMPATIBLE_KEY_IDENTIFIABILITY_DIAGNOSTIC_REPORT.md'
Path(report).write_text('''# E499 — High-fit keys agree on five wrong words; singleton explanation fails

P1reading/boundary audit passes for every80×718case. All80keys give distinct complete reading vectors. Across the partial list,714source word occurrences are unanimous, but five of those readings are wrong; four other occurrences vary. This is uncertified consensus from a censored list, not a language probability or a reliable complete decoding. The actual key and reading vector are absent from these80returns.

There are56,821word/key cases where changed key values are not exercised, and619where the whole word changes. No correct word masks a changed unit boundary in this set; the earlier E482boundary-shift result remains a separate control. High word accuracy mostly reflects unchanged units, with rare discrepancies, rather than universal key correctness.

The unit/word incidence graph has two components: five units in four word occurrences, and214units in714occurrences. This is co-occurrence of opaque engineering units, not physical glyph similarity or a claim that the manuscript has two scripts. P2FAIL: no singleton unit occurs exclusively in one-unit words, so no preregistered singleton counterfactual is constructed. The graph explanation is not broadened after seeing results. Rare-unit relationships and contextual dictionary ambiguity remain possible next questions.

Twelve graph/boundary fixtures pass. Frozen before independent scalar string-boundary and graphBFSaudit versus productionunion-find. All57,440rows and retained component/consensus facts checked; shared literal operations. No new inferred key, native/protected text, images, model training or cloud resources. Producerbody10.80seconds/guard13.06, auditguard2.95seconds, no physicaldiskerrors.

The actual full key plus80distinct valid returned keys already demonstrate multiple model solutions, even though the search is unfinished; the singleton mechanism itself did not explain them. This follows directly from preserved complete-key dictionary checks, not a new exhaustive solution count. At least81different known-source reading vectors are compatible under the word-membership model. More search can recover the actual answer into a list, but word membership alone cannot select it uniquely. Next test specific rare-value swaps or justified contextual constraints in a separately registered diagnostic. No native translation is established.

## Plain-language explanation

**Question.** Why do the keys look so accurate while still differing from the real answer?

**Approach.** We compared every word and unit value across all80keys, and checked a proposed disconnected-symbol explanation.

**Findings.** Most words never use the disputed values. All keys agree on five wrong words, while four other words vary. The specific isolated-symbol explanation fails.

**Limitations.** Agreement in an unfinished list is not certainty. A dictionary accepts several complete readings, so dictionary fit alone cannot identify the intended text.

**Next step.** Examine the rare-value ambiguities and what extra constraints could resolve them, preserving the failed explanation.
''',encoding='utf8')
dump(Path('results/E499/retention_validation.json'),dict(status='preserved_identifiability_diagnostic_singleton_P2_FAIL',reading_vectors=80,unanimous_partial_words=714,unanimous_wrong=5,varying_words=4,source_components=2,at_least81_model_compatible_known_reading_vectors=True,no_singleton_witness=True,no_native_translation_evidence=True))
print(dict(sealed=seal('E499',report,'E499 all80knownkeys give distinctreadings;714partial-unanimouswords includefivewrong, singletonP2fails. Exact57440rows/BFSauditpass;dictionaryfit alone nonunique,no native.', ['src/statistics/unit_word_incidence.py','src/statistics/unit_expansion_boundary_diagnostic.py','tests/test_unit_word_incidence.py','tests/test_unit_expansion_boundary_diagnostic.py'],'Already-exposed known reading/key diagnosis with failed singleton mechanism and uncertified partial consensus',bindings)))
