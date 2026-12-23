from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E297/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass' and v['scientific_fixtures']==20 and v['old_new_scientific_records_equal']==692 and s['predictions']==v['predictions']
guards=[check_guard(t) for t in ('E297_shared_growth_qualification_v1','E297_independent_shared_growth_v1')]
report='reports/E297_SHARED_GROWTH_QUALIFICATION_REPORT.md';assert not Path(report).exists()
gates='\n'.join(f'- {k}: **{"PASS" if p else "FAIL"}**.' for k,p in s['predictions'].items())
Path(report).write_text(f'''# E297: exact shared intermediate growth

Independent arithmetic audit PASS; {sum(s['predictions'].values())}/4 registered gates PASS. This reorganizes addition in the qualified E295 method and retains its source, writing denominator, original support and all labelled paths. [Protocol/proof](../experiments/E297_shared_growth_proof_and_protocol.md); [validation](../results/E297/v1/validation.json); [original resource failures](E296_REVERSE_OPEN_SCALING_REPORT.md).

## Method and verified result

At a fixed observation position, incoming original-suffix length and block growth depth, merge all intermediate contributions by the complete spelling-automaton/head state before growing further or choosing an action. Future operations depend only on that state and complete remaining suffix length; growth depth still determines rule eligibility and wildcard length. Extension, scaling and first-moment updates distribute over addition. Different observation positions, original lengths or block lengths remain separate. This preserves the original forward source factors and every previous path history; it is not pruning, a beam, a best-path calculation or a differently normalized language model.

All692 full scientific result vectors agree exactly with saved E295 results: probability, original-length posterior, rule/background/literal/opportunity counts, support and action-state counts. The independently frozen forward enumerator checks70,048 original terms, {v['labelled_writing_paths']:,} labelled paths, {v['exact_moment_entries']:,} moment entries,254 source boundaries/tail bounds and all conservation identities. All20 scientific fixtures pass, comprising the16 unchanged E295 fixtures selected for this new class plus4 grouping-specific checks. The original fixture files/kernels/results remain unmodified.

Growth intermediate states total{s['old_total_growth_states']:,} originally versus{s['new_total_growth_states']:,} shared across the same692 cases; {s['strict_growth_savings']} cases use strictly fewer, none uses more. These counters measure this implementation's merged intermediate insertions; they do not establish a general complexity or wall-time speed claim. Exact action-state counts agree. Supported derivative checks{v['supported_score_checks']} pass at fixed tolerance1e-6, maximum absolute error{v['maximum_score_error']:.3g}; {v['unsupported_score_cases']} unsupported scores remain unscored. Moment-disabled probability/length vectors agree exactly.

## Registered predictions and operations

{gates}

The last operational gate also requires at least one strict growth reduction. Producer{s['seconds']:.3f}s, peak{s['memory']['peak_working_set_bytes']/2**20:.1f}MiB; independent audit{v['seconds']:.3f}s including prior hashes. Closed guard wall times{guards[0]['seconds']:.3f}/{guards[1]['seconds']:.3f}s, no storage event. {v['prior_unique_hash_checks']:,} prior hashes unchanged. No historical/native/protected input, downloads, source fitting, GPU/Azure, key/language/meaning adoption, publication/contact or reset.

## Interpretation and next decision

Observation: this reorganization preserves all tested arithmetic while reducing measured intermediate states. Inference: qualify it for a separately registered matched repetition of E296 controls and caps. Do not infer practical historical cost from these tiny examples or extend limits to manufacture an operational success. Word-mode decoding, floating computation and source/unknown-literal learning remain unqualified. Probability marginalization alone supplies no manuscript meaning.

## Plain-language explanation

**Question.** Can we avoid repeating the same work without losing any possible readings?

**Approach.** Combine equivalent possibilities earlier and check every probability and uncertainty count against the original calculation and a slower independent method.

**Findings.** All692 scientific answers stay exactly the same, and some intermediate work is reduced.

**Limitations.** This is an implementation result, not a translation or proof that real historical cases will be affordable.

**Next step.** Repeat the larger resource examples with identical limits and preserve the earlier failures.
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,all_workers_closed_before_seal=True))
n=seal('E297',report,f'Shared-growth exact qualification PASS:692 old/new full scientific vectors equal,70,048 exhaustive terms/254 source boundaries/20fixtures/{v["supported_score_checks"]} supported scores; all4gates PASS. Growth states{s["old_total_growth_states"]}→{s["new_total_growth_states"]}, original code/results preserved. Next identical-cap resource comparison, no historical/native word-mode claim.',['src/statistics/shared_growth_reverse_evidence.py','tests/test_shared_growth_reverse_evidence.py'],'Exact regrouping qualification preserving supplied-source probabilities and first moments; synthetic only')
print(dict(status='sealed',paths=n))
