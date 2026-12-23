from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E295/v1');s=load(O/'summary.json');v=load(O/'validation.json')
assert v['status']=='pass' and v['complete_observations']==692 and v['original_probability_path_terms']==70048 and v['source_boundary_words']==254 and v['scientific_fixtures']==16
assert s['predictions']==v['predictions']
guards=[check_guard(t) for t in ('E295_reverse_open_qualification_v1','E295_independent_reverse_open_v1')]
report='reports/E295_REVERSE_OPEN_EVIDENCE_QUALIFICATION_REPORT.md';assert not Path(report).exists()
gates='\n'.join(f'- {k}: **{"PASS" if value else "FAIL"}**.' for k,value in s['predictions'].items())
text=f'''# E295: exact evidence beyond a fixed dictionary

Independent numerical audit PASS; {sum(s['predictions'].values())}/4 registered gates PASS. This verifies the probability calculation on artificial controls. It is not a word decoder, historical result or Voynich reading. [Protocol](../experiments/E295_reverse_open_qualification_protocol.md); [validation](../results/E295/v1/validation.json); [preceding matched recovery result](E294_MATCHED_INVENTORY_RECOVERY_REPORT.md).

## Calculation and verification

A supplied positive-EOS order-two source generates originals of any finite length. Every action emits a nonempty observation and consumes at mostB originals, so an observation of lengthm limits compatible originals toBm without supplying the true length. The implementation constructs original spellings backwards using a reversed spelling automaton, suffix length and the first two suffix characters. Source transitions remain the original forward probabilities; the reverse extension factors are potentials, never independently normalized.

Every available rule, including a nonmatching emission, appears in the full writing denominator. Literal, wildcard and rule collisions remain distinct labelled paths. States merge only when future source factors, rule availability, suffix length and observation position agree. Exact rational arithmetic sums probability mass and first-moment numerators. It returns evidence, original-length posterior, expected rule/background/literal choices and opportunity-context counts; it deliberately returns no most-probable original word.

The separately frozen reference enumerates every short original and each complete forward writing path, without importing the reverse automaton, state merging or source-potential code. All692 observation evidences and moment vectors match exactly across two source models and five channel controls. It checks70,048 original probability/path terms, {v['labelled_writing_paths']:,} labelled writing paths and {v['exact_moment_entries']:,} exact moment entries. All254 empty/short/interior/EOS source products match the independently constructed forward source. Positive stopping probabilities, residual tail bounds, action-count conservation and consumed-length conservation pass.

All16 fixtures pass, including overlapping spellings, failure-link outputs, nonmatching denominator alternatives, Unicode/composite emissions, zero support and both resource exceptions. Evidence-only and moment-enabled calculations agree exactly. The derivative identity chosen-rule expectation minus opportunity normalization matches independent central differences in log evidence on {v['supported_score_checks']} supported score cases, maximum absolute error{v['maximum_score_error']:.3g} with fixed tolerance1e-6; {v['unsupported_score_cases']} unsupported score cases remain unscored. Finite differences are approximate; principal evidence/moment equalities are exact.

## Registered predictions and measured resources

{gates}

Producer{s['seconds']:.3f}s, peak{s['memory']['peak_working_set_bytes']/2**20:.1f}MiB, maximum{s['maximum_action_states']} action states and{s['maximum_growth_states']} growth states. Independent audit{v['seconds']:.3f}s includes old-artifact checks. Closed guarded wall times{guards[0]['seconds']:.3f}s producer and{guards[1]['seconds']:.3f}s audit. {v['prior_unique_hash_checks']:,} prior unique hashes remain intact. No storage event is recorded. Exact inputs, outputs, full moments, unsupported cases and code/runtime bindings are retained. Local CPU only; no historical/native/protected text, GPU, Azure, downloads, publication, contact or reset.

## Interpretation and decision

Observation: this particular reverse sum agrees with exhaustive forward enumeration on the declared small controls. Inference: it is qualified for a separately registered resource pilot. The proof explains why its merged state is sufficient; the tests do not establish practical scaling, globally optimal parameter learning, unknown language identity or meaningful native units. Correct total probability is distinct from the most probable whole word: maximizing a labelled path would change the question. The supplied language model and literal identities remain substantial supervision.

Next measure realistic alphabet/rule/consumption dimensions before historical fitting. A resource failure must be retained as incomplete computation, never interpreted as zero probability or a decoded word. Later floating arithmetic, word-mode inference, dictionary/open residual decomposition and source/unknown-literal fitting require their own registered qualification. No simple rate/restart grid is reopened.

## Plain-language explanation

**Question.** Can we count possible original words even if some are missing from a dictionary?

**Approach.** Build possibilities backwards and combine ones that have identical future consequences. Compare every result with a slower method that lists every short original and every way it can be written.

**Findings.** The probability and uncertainty calculations agree exactly on692 small examples. The saved checks also verify abbreviation counts and word lengths.

**Limitations.** This does not yet choose the best original word or translate anything. The language and ordinary letters are supplied, and bigger examples may be expensive.

**Next step.** Measure larger examples with strict time limits, then decide whether this method can support the historical practice decoder.
'''
Path(report).write_text(text,encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',writer_sha256=sha(__file__),report_sha256=sha(report),plain_language_complete=True,all_workers_closed_before_seal=True))
n=seal('E295',report,f'Exact reverse open-source evidence/moments qualified:692 observations/70,048 exhaustive original terms/254 source boundaries/16 fixtures, all{sum(s["predictions"].values())}/4 gates PASS; {v["supported_score_checks"]} supported derivative scores. No word mode, historical/native input or unknown-language result. Next separately registered dimension resource pilot.', ['src/statistics/reverse_open_spelling_evidence.py','tests/test_reverse_open_spelling_evidence.py'],'Supplied artificial source/channel exact probability qualification, not historical recovery or native decipherment')
print(dict(status='sealed',paths=n))
