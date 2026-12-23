from pathlib import Path
s=Path('tools/report_E177_recurrent_FIT.py').read_text(encoding='utf-8-sig').replace("v=load(O/'validation.json')", "v=load('results/E177/v2/validation.json')")
s=s.replace('# E177: Frozen-budget recurrent known-script practice comparison','# E177: Negative recurrent practice result with preserved numerical failure')
s=s.replace('## Fixed question and corpus','The original E177 numerical gate remains FAIL; its original validation is absent. The separate version2 audit verifies fixed endpoint outputs and metrics, not a full original experiment PASS.\n\n## Fixed question and corpus',1)
a=s.index('Allfixed work completed.');b=s.index('\n\nPhysical glyph',a)
s=s[:a]+'''The original independent audit reached194literal qualifications,352scalar source features,600sampling rounds/153,600updates and31fulloptimizer checkpoints, then failed its original1e-10scalar/matrix predicate. The complete original failed code/log remains. E183 separately reconstructed all1,088emission/hidden matrices bit-exactly, finding5gate failures in mismatched controls and no frame/greedy changes. The original gate is not changed or retroactively passed.

The version2 endpoint audit reuses E183verified matrices and checks {v['fixture_tests']}fixtures, {v['outputs_verified']}fixed outputs,56primary/64subsetmetrics, {v['independent_graph_probabilities']}independent exactgraph probabilities and {v['pruned_prefix_bounds']}beam lowerbounds. It does not rerun raw-source qualification or training. {v['prior_unique_hash_checks']}priorsealed paths pass. [Scoped output audit](../results/E177/v2/validation.json), [original failure](../results/E177/v1/verification_failure_v1.json), [precision report](E183_RECURRENT_PRECISION_REPORT.md), [summary](../results/E177/v1/summary.json), [metrics](../results/E177/v1/metrics.json), [subsets](../results/E177/v1/subset_metrics.json) and [endpoint](../results/E177/v1/final_model_freeze.json) preserve the result. Beam replay uses the same previously qualified export recursion; selected/reference sequence probabilities are independently calculated. Finite-width pruning does not certify globally most likely transcripts.
''' + s[b:]
s=s.replace('We have checked numerical correctness and fixed training results;','We have separately checked fixed output records, but the original numerical gate remains failed;')
s=s.replace("dump(O/'report_tables.json'", "dump(Path('results/E177/v2')/'report_tables.json'")
p=Path('tools/report_E177_recurrent_FIT_v2.py');assert not p.exists();p.write_text(s,encoding='utf-8')
s=Path('tools/verify_E177_report.py').read_text(encoding='utf-8-sig');s=s.replace("assert not (O/'report_validation.json').exists()", "assert not Path('results/E177/v2/report_validation.json').exists()")
s=s.replace("t=load(O/'report_tables.json')", "t=load('results/E177/v2/report_tables.json')")
s=s.replace("load(O/'validation.json')['status']=='pass'", "load('results/E177/v2/validation.json')['status']=='pass' and not Path('results/E177/v1/validation.json').exists() and 'original E177 numerical gate remains FAIL' in text")
s=s.replace("dump(O/'report_validation.json'", "dump(Path('results/E177/v2')/'report_validation.json'").replace("load(O/'report_validation.json')", "load('results/E177/v2/report_validation.json')")
p=Path('tools/verify_E177_report_v2.py');assert not p.exists();p.write_text(s,encoding='utf-8')
