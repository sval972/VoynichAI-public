from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E287/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass' and v['case_family_diagnostic_checks']==1500
guards=[check_guard(t) for t in ['E287_signature_ceiling_v1','E287_independent_signature_ceiling_v1']];report='reports/E287_FIXED_PRIOR_SIGNATURE_CEILING_REPORT.md'
rows=[]
for family,g in s['groups'].items():
    a=g['ALL'];rows.append(f"| {family} | {a['outside_support']} | {a['same_signature_exclusions']} | {a['conservative_correct_upper_bound']}/500 | {g['CHANGED']['conservative_correct_upper_bound']}/181 |")
Path(report).write_text(f'''# E287: what a change of rule weights cannot repair

The independent audit PASSes. Two of four registered diagnostic predictions PASS, two FAIL: the proposal-family ceiling is 416 rather than at most405, and extra annotated rules raise it by only one rather than at least ten. The sufficient equivalence test finds substantially less unavoidable ambiguity than expected. This is answer-informed historical diagnosis, not decoding. [Protocol](../experiments/E287_fixed_prior_signature_ceiling_protocol.md); [validation](../results/E287/v1/validation.json).

## Fixed-prior exclusions

For every candidate word, the signature includes length, literal equality at every observed position and all spelling-rule availability at every original position. Identical signatures imply identical conditional writing likelihood for every valid rule-weight setting. Within that class, posterior ratios therefore follow the fixed dictionary priors. A sufficiently larger-prior competitor, or an equal-prior earlier lexical tie, can prevent the true original from being the selected mode. Positive wildcard support and original-word omissions remain fixed.

These are sufficient exclusions only. Different signatures may still be effectively or exactly indistinguishable; weights are shared across all cases and not chosen separately. The retained upper bounds can be loose and need not be achievable. They do not prove an optimizer, missing rules or the current source prior is adequate.

| Rule family | Outside support | Additional forced errors | Conservative correct ceiling | Abbreviated ceiling |
|---|---|---|---|---|
{chr(10).join(rows)}

There are 417 originals in positive candidate support, even though421 observations have positive evidence: four supported observations omit their true originals. All additional signature exclusions are abbreviated words; unchanged ceiling253/319 is determined by66 dictionary omissions. The annotated ORACLE_UNION adds known fitting expansion rules while retaining proposal mismatches, source prior, units, literal identities and candidates. It provides extra supervision and is not an inferred mapping.

E286 learned rules actually recover375 overall and122 abbreviated, below the proposal ceiling416/163. The gap of41 is merely not excluded by this test. It is not a promise that another fit can recover41 words. The background-only ceiling396/143 excludes21 supported originals; proposed rule availability refines its signature classes and removes20 of these sufficient exclusions. This is a representational distinction, not evidence that those20 cases were actually corrected.

## Audit and interpretation

The independent reference reconstructs full per-position transition eligibility tables and class membership without importing producer signature or bound code. Its exact rational dominance calculation uses a stricter17-machine-epsilon ratio allowance than the producer's converted16-epsilon bound; every classification agrees. It checks {v['independent_word_transition_table_checks']:,} candidate/family tables, {v['partition_refinement_word_checks']:,} nested-partition word relations, all427 observation queries and1,500 case/family diagnostics. All1,000 existing background/proposal mode checks are consistent with the exclusions. Twelve scientific fixtures and nine summary groups pass; {v['prior_unique_hash_checks']:,} prior unique hashes remain intact.

Producer {s['seconds']:.1f}s, audit {v['seconds']:.1f}s. Both guarded workers closed successfully, no storage events. No new fitting, native/protected text, GPU, Azure, source downloads, reset, publication or external contact.

**Observation:** the inferred rule family already separates most supported originals under this sufficient test. **Inference:** adding annotated rule availability alone offers little improvement to this particular ceiling; it could still materially improve actual probabilities. Fixed dictionary support remains a demonstrated hard limit. **Next experiment:** qualify actual consumed-spelling counts in the sparse model, then compare proposal extraction with and without each unit's own rules. This probes whether existing proposals reinforce themselves through inference. Retain fixed learned weights, all units and all alternatives; freeze revised proposals before annotation assessment. This is not data cross-fitting, since existing weights were learned from the full training groups. No broad restart grid or native adoption follows from this result.

## Plain-language explanation

**Question.** Are wrong guesses unavoidable because the model cannot tell the possible words apart?

**Approach.** I looked for pairs the model treats exactly the same, whatever weights we give its rules. If it always prefers the wrong word through dictionary frequency, changing weights cannot fix that case.

**Findings.** The fallback model has21 such cases. Adding the inferred spellings reduces that count to one. Another83 originals are missing from the available word list.

**Limitations.** This check catches only one kind of failure. It cannot show that every remaining word can be recovered, or that the rules are correct. It uses the known historical answers for diagnosis and gives no Voynich reading.

**Next step.** Test whether a guessed abbreviation meaning biases the next round of guesses toward itself, even when another meaning may be better.
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',writer_sha256=sha(__file__),report_sha256=sha(report),plain_language_complete=True,all_workers_closed_before_seal=True,guard_seconds=[g['seconds'] for g in guards]))
n=seal('E287',report,'Fixed-prior ambiguity diagnostic verified: background/proposal/oracle-union conservative ceilings396/416/417 of500; forced same-signature errors21/1/0 plus83 source omissions. Two of four predictions FAIL; bounds are sufficient and potentially loose, answer-informed not decoding. Next qualify rule-conditioned spelling counts and self-reinforcement control.', ['src/statistics/fixed_prior_signature_bounds.py','tests/test_fixed_prior_signature_bounds.py'],'Answer-informed fixed-family sufficient recovery ceilings, not an achievable optimum or native impossibility theorem')
print(dict(status='sealed',paths=n))
