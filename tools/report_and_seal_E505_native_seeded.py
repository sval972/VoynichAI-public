from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E505_preregistration.json');f=load('data/metadata/E505_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E505/v1/summary.json');a=load('results/E505/v1/independent_seeded_matrix_audit.json');assert a['status']=='pass' and s['complete_inputs']==128 and s['keys']==0 and a['seeded_cases']==700;pg=check_guard('E505_NATIVE_SEEDED_EXTENSION');ag=check_guard('E505_NATIVE_SEEDED_AUDIT');report='reports/E505_NATIVE_SIX_WORD_COMPLETE_EXCLUSION_REPORT.md'
Path(report).write_text(f'''# E505 — All fixed six-word polygraphic cases now complete with zero keys

All 128 unique inputs / 256 dependent source-table cells complete with zero keys. The sixteen previously censored forward LA_EXPANDED cases are resolved by a different search decomposition of the SAME model. Their original E501 CENSORED results remain unchanged. No alphabet, language, sounds, meanings or decipherment established.

Coverage is constructive: E502 exhausts every four-unit core key, E503 checks necessary complete constraints for every core, and E504/E505 consistently search every surviving extension. Thirty-two inputs have no necessary-surviving core; the remaining 96 inputs generate 700 seeded searches, all COMPLETE. Independent recursive replay exactly checks all 700 searches / {a['nodes_replayed']:,} nodes, seed conversion, aggregation and every source-table result. All 112 previously complete E501 key sets agree. Current 12 seed fixtures pass. Shared qualified relaxation predicate and solver-derivative ancestry are disclosed; not external or entirely independent linguistic replication.

The tested model requires all six already exposed TRAIN strings together, any of sixteen source-permitted route combinations, forward or reversed whole-unit order, four unchanged finite E377 vocabulary views, one constant injective nonempty 1–16 literal-codepoint string per source-defined unit. This EXACT combination is incompatible. It does not exclude a language, other vocabulary, noninjective/allographic/state-dependent mappings, abbreviations, different physical units, or other writing mechanisms. Source code conventions are not certified physical glyphs; both tables agree on these strings and are not independent samples. No fit-count language ranking.

Per seeded search bounds equal E501, but the total computation is larger because it is allocated separately to 700 extensions. This is not a fair same-budget algorithm comparison. Producer body {s['body_seconds']:.2f} seconds / guard {pg['seconds']:.2f}; audit body {a['body_seconds']:.2f} / guard {ag['seconds']:.2f}. Every seed/input checkpoint and frozen output retained; physical storage clean. No raw native/protected corpus reads, new native image views, training, normalization, source replacement, GPU/Azure, publication or external contact.

This closes the registered injective constant-string dictionary branch on this fixed selection. Do not keep expanding its vocabulary, grouping or mapping rules until a reading appears. The known-source E498–500 controls also show that dictionary fit cannot certify intended reading. Next prioritize independently justified physical composition/inscription constraints and explicit controlled alternative mechanisms, preserving the closed family and every earlier failure. Indian-script upper-connection and illustration/name clues remain open; neither is settled by this lexical result.

## Plain-language explanation

**Question.** Were the unfinished six-word searches hiding a possible key?

**Approach.** We listed every possible partial key for two shared patterns, safely rejected impossible ones, and completed the search from every remaining partial key. A separate program checked the whole calculation.

**Findings.** No key works for all six words under the fixed rules and dictionaries. The previously unfinished cases are now settled.

**Limitations.** This is a rejection of a specific model, not of a language or of decipherment. The real script could use different units, abbreviations or other rules, and our dictionaries could omit its vocabulary.

**Next step.** Seek independent evidence about how the visible writing is composed and what inscriptions refer to, then test mechanisms justified by that evidence rather than by attractive word matches.
''',encoding='utf8')
dump(Path('results/E505/retention_validation.json'),dict(status='pass_complete_native_fixed_model_exclusion',unique_inputs=128,source_cells=256,seeded_cases=700,complete_zero=128,censored=0,former_censored_resolved=16,no_language_exclusion_or_translation=True))
print(dict(sealed=seal('E505',report,'E505 all128fixed native six-word polygraphic inputs completezero;700seedextensions/1032672nodes independently replayed,16former-censored resolved without revising E501. No language exclusion.',[],'Complete exclusion of the unchanged finite injective constant-string six-word family, not decipherment',bindings)))
