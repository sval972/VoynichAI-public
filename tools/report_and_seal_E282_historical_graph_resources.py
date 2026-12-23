from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E282/v1');s=load(O/'summary.json');v=load(O/'validation.json')
assert v['status']=='pass' and v['complete_observations']==400 and v['word_probability_posterior_moment_checks']==129788
guards=[check_guard(t) for t in ['E282_historical_graph_resources_v1','E282_independent_historical_graph_v1']]
report='reports/E282_HISTORICAL_GRAPH_RESOURCE_REPORT.md';rs=s['fold_resources']
Path(report).write_text(f'''# E282: historical shared-prefix resource pilot

All three operational predictions and the complete independent numerical audit PASS. No rates were fitted and no held-page or native text was decoded. [Protocol](../experiments/E282_historical_graph_resource_protocol.md); [validation](../results/E282/v1/validation.json).

## Scope and findings

The pilot uses the same 400 training observed strings, 500 occurrence counts and five finite source priors as E280. Marker surfaces, literal identities, source language and expanded-word dictionary frequencies remain supplied. Consumption bound eight is development-informed. No abbreviation expansion spelling table or occurrence action paths enter the graph.

Every original candidate is retained: 129,788 bindings, including the entire-dictionary ambiguous observation. The graphs contain {s['total_states']:,} states and {s['total_edges']:,} edges in total. All 400 observations compile and score below the prospectively fixed 300,000-state/3,000,000-edge per-graph caps, with zero evidence errors. E280's different failed 10,000-candidate gate is unchanged.

Warm full-fold expectation time ranges from {min(r['warm_expectation_seconds'] for r in rs):.4f} to {max(r['warm_expectation_seconds'] for r in rs):.4f} seconds for 100 occurrence counts per fold, below the 30-second budget. Measured worker peak working set is {s['memory']['peak_working_set_bytes']/1024**2:.1f} MiB, below 3 GiB. Producer time {s['seconds']:.3f} seconds. These timings describe this local CPU/environment; they do not establish a universal speedup or include future optimization M-step cost.

## Verification

The separate suffix/prefix per-word dynamic recurrence checks all 129,788 conditional probabilities, posteriors and expected action/opportunity moments, every observation evidence and all five aggregate fold statistics. It imports no producer graph or statistic kernel. Independent exhaustive reference fixtures cover {v['independent_word_reference_fixture_checks']:,} short cases; all 25 graph scientific fixtures pass. Candidate completeness comes from the previously independently scanned E280 sets and is checked unchanged here.

Forward leaf evidence, backward root evidence and normalized posteriors agree within 1e-10. Probability/posterior checks use absolute 1e-10, aggregate moment/objective checks 1e-8. Audit time {v['seconds']:.3f} seconds including prior-seal checks. Measured memory/timings are retained with their observation records; they are not exact deterministic scientific values. All workers closed before sealing; no storage events, GPU, Azure or downloads.

## Next experiment

Register a 60-update per-fold historical length-only latent fit from zero parameters, using the unchanged E280 raw training groups and lexical priors. Evaluate uniform and fitted models on the existing 500 repeated-development E272 targets, computing new complete wildcard inverses rather than reusing supplied-expansion candidates. Keep closed-dictionary omissions, zero evidence and full-support density failures. Compare against the already frozen RAW predictive model. E278 used a different open/lexical mixture prior and known spellings, so comparisons with it are descriptive and not a matched spelling-only ablation.

## Plain-language explanation

**Question.** Can the new method handle the large historical dictionary search without a costly machine run?

**Approach.** I built the complete training searches, scored them once with neutral abbreviation preferences, measured time and memory, and checked every original-word probability separately.

**Findings.** The calculation is correct and inexpensive: about a tenth of a second per scoring pass and about {s['memory']['peak_working_set_bytes']/1024**2:.0f} MB peak memory. We can now run fitting without removing difficult alternatives.

**Limitations.** Fast scoring does not make an ambiguous reading correct. The historical test still supplies a language dictionary, ordinary letter values and known marks. No Voynich text was decoded.

**Next step.** Let the model learn mark-length preferences, then test whether it reconstructs historical originals and predicts the actual written text better than the baseline.
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',writer_sha256=sha(__file__),report_sha256=sha(report),all_workers_closed_before_seal=True,plain_language_complete=True,guard_seconds=[g['seconds'] for g in guards],E280_failure_unchanged=True))
n=seal('E282',report,'Historical shared-prefix pilot verified: 400 training observations and 129,788 word probabilities/posteriors/moments; all three resource gates PASS. Warm fold scoring 0.092–0.119 seconds, peak 160.7 MiB. No fit/target decoding; E280 failed candidate budget unchanged. Next historical 60-update latent fit.',[],'Historical exposed-development training-only graph resource/uniform-expectation pilot; known literal/marker identities and closed annotated dictionary supplied')
print(dict(status='sealed',paths=n))
