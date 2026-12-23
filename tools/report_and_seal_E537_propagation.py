from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E537_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E537_output_binding_v1.json')['bindings']};verify_bindings(bindings);a=load('results/E537/v1/independent_table_propagation_audit.json');s=load('results/E537/v1/summary.json');assert a['status']=='pass' and s['P1_all_complete_equal']
for tag in ['E537_TABLE_PROPAGATION_QUALIFIED_FULL_AUDIT','E537_INDEPENDENT_TABLE_ENUMERATION_AUDIT']:check_guard(tag)
report='reports/E537_INDEPENDENT_TABLE_ENUMERATION_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E537 — A second complete method confirms the larger dictionary's 16 keys

Independent unit-domain table propagation completely enumerates the same keys in all 14 frozen E536 cases. The full union has exactly 16 keys; the earlier original/10/25/50-percent word additions have two each, and omitted-word/external-only conditions have zero. Both label presentations agree. This resolves the independent enumeration gap noted in E536, while preserving its original report, code and 180-second timeout unchanged.

## Independent method and why its pruning is safe

Each word constraint has a table of literal dictionary sequences consistent with that query's length and repeated-unit identities. Repeated positions must map consistently, and different observed units must map to different target units. Each observed unit has a domain of possible target labels. Rows incompatible with domains are removed; a unit must retain support in every word containing it. A singleton assignment removes that target from every other unit, and duplicate singleton targets are inconsistent. Repeat to a fixed point, then branch over every value of the smallest remaining nonsingleton domain. Complete leaves must satisfy exact membership and injectivity.

These necessary support removals cannot delete a valid solution; exhaustive branching covers all remaining assignments if no cap fires. The implementation does not import the earlier relational join, word-first backtracker, pattern helper or closed-set graph refinement. It does not require every target value to be used, so it supports dictionary supersets directly. It does not implement full Hall matching propagation; that affects efficiency, not completeness. Fixed time/node/table/solution caps conservatively yield CENSORED, even if a partial list contains zero or one key. Empty observed input has one empty key.

## Correctness and execution

Fourteen scientific fixtures pass, including inconsistent repeats, shared constraints, unused target values, duplicates, literal Unicode lengths and cap behavior. All 15,332 frozen finite query/dictionary cases match independent direct enumeration of observed-unit injections, including the unequal-size cases E535 appropriately refused for its narrower domain. These overlapping finite families test program correctness, not statistical generalization.

All 14 saved source cases complete within fixed caps. Full-union cases each visit 31 nodes with 35 propagation passes and take about 1.9–2.0 seconds including worker launch in this run. The full qualification/source phase takes about 14 seconds of worker execution (guard duration about 17 seconds). Timing describes these cases, not a controlled fair speed comparison or general worst-case guarantee. The independent final audit replays all finite direct assignments, checks every complete decoded set against the separately implemented E536 relational producer and verifies all returned full-word constraints. No source, dictionary, unitization, hash labels, true-word order or original timeout was changed to achieve agreement.

The actual known key and E500 countermodel remain in every oracle-retaining positive case. Known-unit and dictionary assumptions do the substantive work. They are supplied by a constructed modern reference, not inferred physical glyphs or an established manuscript language. More compatible keys under added words demonstrate dictionary-dependent ambiguity; they do not provide translation confidence or semantic correctness. No new native/protected text/images, language model fitting, source acquisition, GPU/Azure, publication or researcher contact occurred. Storage guards close cleanly; the separately notified source transfer continues independently.

## Next step

Carry these exact results into the internal methods paper with a clear distinction between known-generator recovery, incomplete vocabulary failure, contextual ranking failure and native decipherment. Prioritize independently grounded physical writing units and semantic relationships for manuscript progress, rather than enlarging an already excluded finite native model until it fits.

## Plain-language explanation

**Question.** Can another program finish checking whether the larger word list permits exactly the reported answers?

**Approach.** The new program removes unit choices that no complete word can support, then tries every unresolved choice. We checked it against small cases whose every possible answer can be listed directly.

**Findings.** It independently confirms all saved results, including exactly 16 answers for the largest list. The earlier program's timeout is still recorded.

**Limitations.** This solves a known test problem under supplied rules and dictionaries. It does not tell us Voynich's real units, language or meanings.

**Next step.** Explain this method evidence in the paper and use manuscript images to test the physical assumptions that remain unknown.
''',encoding='utf8')
dump(Path('results/E537/retention_validation.json'),dict(status='pass_independent_complete_superset_enumeration',fixtures=14,toy_cases=15332,full_cases=14,full_union_keys=16,original_timeout_preserved=True,no_native_decipherment=True))
print(dict(sealed=seal('E537',report,'E537 independently qualifies unit-table propagation14fixtures/15332finite cases and completely matches all14E536sets, including16full-union keys. Original180s timeout unchanged; supplied known rule/vocabulary, no native translation.', ['src/statistics/unit_table_propagation.py','tests/test_unit_table_propagation.py'], 'Independent complete enumeration of frozen known-unit dictionary-superset controls',bindings)))
