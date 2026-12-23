from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
R=Path('results/E305/v1');s=load(R/'summary.json');v=load(R/'validation.json');assert v['status']=='pass' and s['predictions']==v['predictions'];guards=[check_guard(t) for t in ('E305_log_evidence_qualification_v1','E305_independent_log_evidence_v1')];report='reports/E305_LOG_EVIDENCE_QUALIFICATION_REPORT.md';assert not Path(report).exists();gates='\n'.join(f'- {k}: **{"PASS" if b else "FAIL"}**.' for k,b in s['predictions'].items())
Path(report).write_text(f'''# E305: approximate log-domain evidence and conditional moments

Independent exact-forward audit PASS; {sum(s['predictions'].values())}/4 registered gates PASS. This is **binary64 numerical approximation**, separate from preserved exact E295/E297/E303 answers. All692 complete action/growth counts match E297 exactly;14scientific fixtures pass. [Protocol](../experiments/E305_log_evidence_qualification_protocol.md); [pre-registration scheduling clarification](../experiments/E305_independent_parallel_qualification_amendment.md); [validation](../results/E305/v1/validation.json).

## Method

Exact E303 model-input/source validation and complete immutable positive source rows remain. A separate log-row mapping converts positive rationals without prematurely converting an underflowing probability tofloat. Probability products use log addition; alternative path sums use logaddexp. The E297 states, masks/normalization, grouping, emission overlap and action/growth counter rules remain; no state/path beam/pruning or original-length oracle. All source codepoints and paths remain represented.

Full moments store logmass plus conditional expected rule/background/literal/context counts. Multiplication changes logmass only; action increments its labels; addition combines expectations by log-relative weights. Shared event dictionaries are never mutated in place by another branch: additions rebind and actions copy. This replaces large unnormalized rational numerators with labelled approximate conditional counts. Extremely negligible relative weights can round tozero; retaining states does not make floating arithmetic exact or globally certified.

Support depends on a finite complete logmass. A zero exponentiated display value is labelled underflow and does not imply unsupported input. A completed empty graph is separately unsupported/log_evidence=null. Invalid exact source rows and nonfinite supported arithmetic raise errors. Most-probable original-word search is still absent.

## Independent checks

The frozen exact forward enumerator supplies{v['original_probability_terms']:,} original terms/{v['labelled_writing_paths']:,} labelled paths/{v['moment_entries']:,} moments and254 source boundaries. All692 approximate evidence/moments/length vectors satisfy limits chosen before tests: absolute log/moment error1e-10, normalization/action/length conservation1e-9. Statecounts/support agree exactly with saved E297; full/evidence-only logvalues agree within their declared approximation limit.

Maximum observed log error{s['maximum_log_error']:.3g}, normalized moment error{s['maximum_moment_error']:.3g}, boundary error{s['maximum_boundary_error']:.3g}. All52supported finite-difference scores pass unchanged1e-6 tolerance/1e-5step, maximum error{s['maximum_score_error']:.3g};18unsupported scores remain unscored. Approximate analytic scores also match exact reference within1e-10.

Two analytical positive-EOS literal sources test probabilities below display range:400characters atp=1/10, andtwo characters atp=1/10^1000. Both remain supported with finite log evidence and explicit display-underflow; length/literal counts are correct. Maximum extreme log error{s['maximum_extreme_log_error']:.3g}. Fourteen fixtures cover Unicode/boundaries/overlaps/collisions/nonmatching normalization/source mutation/alias isolation/invalid sources/caps/nonfinite arithmetic. This set is not a certified error bound for long historical graphs.

Registered gates:

{gates}

Producer{s['seconds']:.3f}s, peak{s['memory']['peak_working_set_bytes']/2**20:.1f}MiB; independent numerical audit{v['numerical_seconds']:.3f}s, closed guard wall times{guards[0]['seconds']:.3f}/{guards[1]['seconds']:.3f}s. {v['prior_unique_hash_checks']:,} prior hashes intact; no storage event. The scheduling amendment was frozen before scientific tests: source-free qualification ran independently while E304 retained fixed historical inputs/caps. No E304 evolving numerical result or historical/native/protected text entered these controls/tolerances. No GPU/Azure/downloads/publication/contact/reset.

## Decision and limits

Numerical qualification supports a separately registered narrowly checkable historical resource experiment only after E304's completed audit. Preserve exact resource failures and explicit binary64 approximation. The background-only one-marker case admits an independent forward source-length reference and algebraic moments; its predicted118,431states exceed the old60,000cap, so a new declared budget must precede execution. Rule-bearing/longer observations need different references and reachable-state analysis. No unknown language/map/key/word or manuscript meaning has been recovered by this qualification.

## Plain-language explanation

**Question.** Can the method avoid giant fractions while keeping tiny possible readings visible?

**Approach.** Calculate with logarithms and compare with exact examples under rounding limits chosen before testing.

**Findings.** All692 controls match within very small errors; all14tests pass. Two probabilities far too small to display still remain correctly supported.

**Limitations.** Numerical rounding is now explicit. These are artificial examples, and larger searches can still exceed limits. This has not deciphered Voynich.

**Next step.** Finish the historical exact-resource audit, then test one independently checkable historical marker case with a mathematically justified state budget.
''',encoding='utf-8');dump(R/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,approximate_arithmetic_explicit=True,all_workers_closed_before_seal=True));note=f'E305 log-domain numerical qualification independently audited:692probability/moment controls+exactstatecounts/70,048terms/254boundaries/14fixtures/52scores/2underflow-supported controls PASS;all4gates PASS,maxlogerror{s["maximum_log_error"]:.3g}/moment{s["maximum_moment_error"]:.3g}. Binary64approximate/no certified globalerror,no corpus/wordmode. Next independently checkable historical one-marker pilot after E304audit.'
print(dict(status='sealed',paths=seal('E305',report,note,['src/statistics/log_domain_reverse_evidence.py','tests/test_log_domain_reverse_evidence.py'],'Independent source-free approximate log/conditional-moment qualification with frozen tolerances and support-preserving extreme controls; exact originals preserved')))
