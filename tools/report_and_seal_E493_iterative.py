from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E493_preregistration.json');f=load('data/metadata/E493_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E493/v1/independent_finite_and_depth_audit.json');s=load('results/E493/v1/summary.json');assert a['status']=='pass';check_guard('E493_ITERATIVE_QUALIFICATION');check_guard('E493_ITERATIVE_AUDIT')
report='reports/E493_ITERATIVE_DICTIONARY_ENGINE_REPORT.md'
Path(report).write_text('''# E493 — Iterative engine handles deep constraints without changing the model

The typed production adapter uses the already frozen E492 explicit-stack engine. Its audit ancestry is disclosed: the twelve known-case regression matches are shared-engine conformance, not a new independent inference algorithm. Original recursive tools and all failed known searches remain intact.

P1 finite qualification passes: twelve toy cases, nine complete/three capped, independently checked against 378 whole codebooks. All twelve E492 known cases reproduce keys, counters and censoring exactly. P2 the synthetic 1,500-word constraint set completes with the sole compound key 0→ab, 1,504 nodes and 1,500 word checks. The original recursive engine raises the expected RecursionError on that same deep setup. Runtime recursion limit remains 1,000, unchanged; this is a stack-depth failure, not a storage fault or a decoding breakthrough.

Unittest discovers 24 fixtures: imported original class, inherited adapter cases and two added depth/input cases. Some inherited methods directly exercise the original recursive function; that shared coverage is retained rather than counted as independent new checks. The finite and stress mathematical audit calls no production search. Outputs frozen before audit; producer body15.74seconds/guard18.99, auditguard2.98seconds, no physical disk errors.

No new natural text, native/protected data, images, cloud or model training. Next separately test a complete fixed known word set under the same literal unit-string model. More constraints may reject arbitrary early keys, but recovery, uniqueness and improved speed have not yet been demonstrated on such a test.

## Plain-language explanation

**Question.** Can the search handle many word constraints without crashing because its functions call themselves too deeply?

**Approach.** We used an explicit task stack and checked small exhaustive cases, old results and a deliberately long artificial example.

**Findings.** The iterative version handles the long example; the old recursive version reaches Python's depth limit. Small-case answers and old results remain identical.

**Limitations.** This improves reliability, not understanding of Voynich. Larger real constraint sets still need testing.

**Next step.** Use all words from one fixed known source to test whether added evidence helps recover its key.
''',encoding='utf8')
dump(Path('results/E493/retention_validation.json'),dict(status='pass_iterative_depth_qualification',fixtures=24,toy_cases=12,known_shared_engine_regressions=12,stress_rows=1500,recursion_limit_unchanged=1000,original_recursive_depth_failure_preserved=True))
print(dict(sealed=seal('E493',report,'E493 iterative engine passes finite378codebooks/24discoveredfixtures,12shared-engineknownregressions and1500wordstress;recursive depthfailure retained. No new native data.', ['src/statistics/unit_expansion_dictionary_iterative.py','src/statistics/unit_expansion_dictionary_on_demand.py','tools/E492_independent_on_demand_replay.py','tests/test_unit_expansion_dictionary_iterative.py','tests/test_unit_expansion_dictionary_on_demand.py','tests/test_unit_expansion_dictionary.py'],'Explicit-stack reliability qualification, shared known regression versus independent finite/depth audit disclosed',bindings)))
