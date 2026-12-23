from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E285/v1');s=load(O/'summary.json');v=load(O/'validation.json')
assert v['status']=='pass' and v['joint_qualification_pass'] and v['fixtures']==31 and v['EM_fixed_base_Mstep_gradient_checks']==60
guards=[check_guard(t) for t in ['E285_sparse_rule_qualification_v1','E285_independent_sparse_rule_v1']]
report='reports/E285_SPARSE_RULE_QUALIFICATION_REPORT.md'
Path(report).write_text(f'''# E285: spelling-dependent rules with a fixed wildcard background

All three registered qualification gates and the independent arithmetic audit PASS. This is a source-free mathematical qualification, not a historical recovery or Voynich reading. [Protocol](../experiments/E285_sparse_spelling_rule_qualification_protocol.md); [validation](../results/E285/v1/validation.json).

## The model and why the denominator changes

Copying has weight one. A proposed spelling rule competes only where its consumed letters match the candidate original. A small positive wildcard weight preserves all marker/length alternatives. Every available rule and background action enters the normalization, even if its output does not match the observation. If a rule and a wildcard action emit the same mark from the same substring, both remain distinct paths.

The fixed base is one plus the number of marker units times the available consumption lengths times the background weight. It varies with remaining original length. The new ridge-one Newton M-step uses this base in its likelihood, gradient and Hessian; reusing the old literal-only denominator would be incorrect.

Words share calculation only if their original lengths, literal matches against the observed text and complete per-position spelling-rule availability agree. Shared beginnings alone are insufficient because the next letters can enable different rules. This grouping remains an execution optimization, with every original posterior retained.

## Independent qualification

| Check | Verified result |
|---|---|
| Conditional probability and rule/background/context moments | {v['word_probability_fixedbase_rule_background_count_checks']:,} word/output cases from {v['exhaustive_paths']:,} exact paths |
| Complete dictionary candidate sets and posteriors | {v['complete_candidate_posterior_observations']:,} observations; {v['conditional_word_posterior_checks']:,} original-word checks |
| Normalization | 124 conditional word models and four complete source mixtures sum to one |
| Fitting | 61 independently reconstructed likelihoods and 60 fixed-base M-step gradient checks |
| Scientific fixtures | 31 pass, including numerical derivatives and an independent scalar optimum |

The four cases cover literal/rule/background collisions, multiple available rules, overlapping composite marks, a larger background and no spelling rules. All originals are the 31 binary words of lengths zero through four; a supplied finite source prior assigns rank-based masses. Exact reference path enumeration imports no producer statistics or optimizer kernel.

The fitting control uses a known six-word prior and 20 exact expected raw observation counts totaling 1,000 under one declared generating model. Natural-log data loss changes from {-s['initial_log_likelihood']:.6f} to {-s['final_log_likelihood']:.6f}. Sixty penalized updates are nondecreasing and improve at least .001; final parameter change is {s['final_parameter_change']:.3g}. These are constructed expected counts, not 1,000 independent sampled observations. Neither a global optimum nor unknown spelling discovery follows from this qualification.

Producer {s['seconds']:.3f} seconds; audit {v['seconds']:.3f} seconds including prior hash checks. All logs closed before sealing, no storage events, GPU, Azure, downloads or historical/native corpus reads.

## Next comparison and limitations

Separately register historical BACKGROUND_ONLY, TOPRULE_UNIFORM and TOPRULE_LATENT with the same closed source prior and fixed background. Use every eligible E284 spelling proposal, including annotation mismatches, without choosing rules by assessment. Fit rates only from raw/count training inputs. Reuse the existing development targets, retain all candidate alternatives and closed-word gaps, compare recovery and clearly conditional common-support density. Known literal/marker identities and language remain substantial supervision.

## Plain-language explanation

**Question.** Can we test proposed abbreviation meanings without ruling out other possible readings?

**Approach.** A proposal can be used only where its letters match a possible original word. A small fallback probability keeps alternative expansions possible. I checked all short examples by listing every path separately.

**Findings.** The probabilities, uncertainty and fitting calculations agree. The method correctly keeps different word endings separate even when their beginnings look the same.

**Limitations.** This verifies the calculations; it does not show that the historical proposals or any Voynich reading are correct. Known dictionaries and ordinary letter values remain supplied.

**Next step.** Test all learned historical proposals against a matched model that has the same fallback allowance but no spelling rules.
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',writer_sha256=sha(__file__),report_sha256=sha(report),all_workers_closed_before_seal=True,plain_language_complete=True,guard_seconds=[g['seconds'] for g in guards]))
n=seal('E285',report,'Sparse spelling-rule/background channel qualified: 31 fixtures, 6,086 exact word/moment checks, 998 complete posterior observations and 60 fixed-base M-step updates. All three gates PASS; source-free only. Next register matched historical background/uniform-rule/latent-rule comparison.', ['src/statistics/sparse_spelling_rule_channel.py','tests/test_sparse_spelling_rule_channel.py'],'Source-free availability-dependent spelling-rule arithmetic and fixed-base fitting qualification; no historical/native recovery claim')
print(dict(status='sealed',paths=n))
